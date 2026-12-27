#!/usr/bin/env python3
"""Linux-side MVS data-set helper for the BCPL-for-MVS project."""

from __future__ import annotations

import argparse
import copy
import importlib.util
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "dspal.yaml"
LOCAL_CONFIG = ROOT / "config" / "dspal.local.yaml"
SUBMIT_JCL = ROOT / "tools" / "mvs" / "submit-jcl"
JOB_SUMMARY = ROOT / "tools" / "mvs" / "job-summary"
DUMP_REPORT = ROOT / "tools" / "mvs" / "dump-report-for-job"



class DspalError(RuntimeError):
    pass


def scalar(text: str) -> Any:
    text = text.strip()
    if not text:
        return ""
    low = text.lower()
    if low in {"null", "~"}:
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    if (text.startswith("'") and text.endswith("'")) or (
        text.startswith('"') and text.endswith('"')
    ):
        return text[1:-1]
    return text


def load_simple_yaml(path: Path) -> dict[str, Any]:
    """Load the mapping/scalar YAML subset used by the current manifest."""
    if not path.is_file():
        raise DspalError(f"configuration file not found: {path}")

    root: dict[str, Any] = {}
    stack: list[tuple[int, dict[str, Any]]] = [(-1, root)]
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DspalError(f"cannot read {path}: {exc}") from exc

    for number, raw in enumerate(lines, 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise DspalError(f"{path}:{number}: tabs are not allowed for indentation")

        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.strip()
        if body.startswith("-"):
            raise DspalError(f"{path}:{number}: YAML lists are not supported yet")
        if ":" not in body:
            raise DspalError(f"{path}:{number}: expected KEY: VALUE")

        key, value = body.split(":", 1)
        key = key.strip()
        if not key:
            raise DspalError(f"{path}:{number}: empty mapping key")

        while stack and indent <= stack[-1][0]:
            stack.pop()
        if not stack:
            raise DspalError(f"{path}:{number}: invalid indentation")
        parent = stack[-1][1]

        value = value.strip()
        if value == "":
            node: dict[str, Any] = {}
            parent[key] = node
            stack.append((indent, node))
        else:
            value = re.split(r"\s+#", value, maxsplit=1)[0].rstrip()
            parent[key] = scalar(value)

    return root


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def require_mapping(config: dict[str, Any], name: str) -> dict[str, Any]:
    value = config.get(name)
    if not isinstance(value, dict):
        raise DspalError(f"config section {name!r} must be a mapping")
    return value


def validate_config(config: dict[str, Any]) -> None:
    if config.get("version") != 1:
        raise DspalError("config version must be 1")

    mvs = require_mapping(config, "mvs")
    runtime = require_mapping(config, "runtime")
    datasets = require_mapping(config, "datasets")

    for key in ("userid", "batch_user", "hlq", "default_unit", "write_boundary"):
        if not mvs.get(key):
            raise DspalError(f"mvs.{key} is required")
    for key in ("docker_container", "reader_host", "reader_port", "printer"):
        if runtime.get(key) in (None, ""):
            raise DspalError(f"runtime.{key} is required")
    if not datasets:
        raise DspalError("datasets mapping is empty")

    for logical, spec in datasets.items():
        if not isinstance(spec, dict):
            raise DspalError(f"datasets.{logical} must be a mapping")
        for key in ("dsn", "type", "dsorg", "recfm", "blksize", "description"):
            if spec.get(key) in (None, ""):
                raise DspalError(f"datasets.{logical}.{key} is required")


def load_config() -> dict[str, Any]:
    config = load_simple_yaml(CONFIG)
    if LOCAL_CONFIG.exists():
        config = deep_merge(config, load_simple_yaml(LOCAL_CONFIG))
    validate_config(config)
    return config


def full_dsn(config: dict[str, Any], spec: dict[str, Any]) -> str:
    dsn = str(spec["dsn"]).upper()
    hlq = str(config["mvs"]["hlq"]).upper()
    if dsn == hlq or dsn.startswith(hlq + "."):
        return dsn
    return f"{hlq}.{dsn}"


def resolve_dsn(config: dict[str, Any], operand: str) -> tuple[str, str | None]:
    value = operand.strip().upper()
    if value in config["datasets"]:
        return full_dsn(config, config["datasets"][value]), value

    if not re.fullmatch(
        r"[A-Z@$#][A-Z0-9@$#-]{0,7}(\.[A-Z@$#][A-Z0-9@$#-]{0,7})*", value
    ):
        raise DspalError(f"invalid MVS data-set name: {operand}")

    hlq = str(config["mvs"]["hlq"]).upper()
    if "." not in value:
        value = f"{hlq}.{value}"
    return value, None


def batch_user(config: dict[str, Any]) -> str:
    return str(config["mvs"]["batch_user"]).upper()


def batch_password(config: dict[str, Any]) -> str:
    value = config["mvs"].get("batch_password")
    if value in (None, ""):
        raise DspalError(
            "mvs.batch_password is not configured; set it in "
            "config/dspal.local.yaml (this file is gitignored)"
        )
    password = str(value)
    if len(password) > 8 or not re.fullmatch(r"[A-Za-z0-9@$#]+", password):
        raise DspalError(
            "mvs.batch_password must be a classic MVS password of 1-8 "
            "letters, digits, @, $, or #"
        )
    return password


def authenticated_job_card(
    config: dict[str, Any], jobname: str, description: str, redact_password: bool
) -> list[str]:
    password = "REDACTED" if redact_password else batch_password(config)
    lines = [
        f"//{jobname:<8} JOB (BCPL),'{description}',CLASS=A,MSGCLASS=A,",
        f"//             USER={batch_user(config)},PASSWORD={password},",
        "//             MSGLEVEL=(1,1)",
    ]
    if redact_password:
        lines.append(
            "//* PASSWORD REDACTED; ACTUAL VALUE COMES FROM CONFIG/DSPAL.LOCAL.YAML"
        )
    return lines


def tcp_reachable(host: str, port: int, timeout: float = 0.75) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except OSError:
        return False


def container_running(name: str) -> tuple[bool, str]:
    try:
        cp = subprocess.run(
            ["docker", "inspect", "-f", "{{.State.Running}}", name],
            text=True,
            capture_output=True,
            timeout=4,
            check=False,
        )
    except FileNotFoundError:
        return False, "docker command not found"
    except subprocess.TimeoutExpired:
        return False, "docker inspect timed out"

    if cp.returncode != 0:
        return False, "container not found"
    return cp.stdout.strip().lower() == "true", cp.stdout.strip()


def cheap_status(config: dict[str, Any]) -> dict[str, tuple[bool, str]]:
    rt = config["runtime"]
    running, container_detail = container_running(str(rt["docker_container"]))
    reader = tcp_reachable(str(rt["reader_host"]), int(rt["reader_port"]))
    hhost = str(rt.get("hercules_host") or rt["reader_host"])
    hport = int(rt.get("hercules_port") or 8038)
    hercules = tcp_reachable(hhost, hport)
    return {
        "container": (running, container_detail),
        "reader": (reader, f"{rt['reader_host']}:{rt['reader_port']}"),
        "hercules": (hercules, f"{hhost}:{hport}"),
    }


def require_reader_ready(config: dict[str, Any]) -> None:
    status = cheap_status(config)
    if not status["container"][0]:
        raise DspalError(
            f"MVS container {config['runtime']['docker_container']} is not running"
        )
    if not status["reader"][0]:
        raise DspalError("JES reader is not reachable at " + status["reader"][1])


def submit_and_wait(
    config: dict[str, Any], deck: str, max_rc: int = 0,
    *, cursor_file: Path | None = None,
) -> tuple[int, str]:
    rt = config["runtime"]
    printer = ROOT / str(rt["printer"])
    if not printer.is_file():
        raise DspalError(f"printer log not found: {printer}")

    # Cleanup K.2: confine every wait to the bytes written after this
    # submission. A caller-supplied cursor is used as given; otherwise a
    # private one is created and removed afterwards. A replaced or truncated
    # printer file stops with an error instead of rereading all history.
    own_cursor_dir: Path | None = None
    if cursor_file is None:
        base = ROOT / "workarea" / "printer-cursors"
        base.mkdir(parents=True, exist_ok=True)
        own_cursor_dir = Path(tempfile.mkdtemp(prefix="dspal-", dir=base))
        cursor_file = own_cursor_dir / "cursor.json"

    with tempfile.NamedTemporaryFile(
        mode="w", encoding="ascii", suffix=".jcl", prefix="dspal-", delete=False
    ) as handle:
        handle.write(deck)
        tmp = Path(handle.name)

    try:
        submit_command = [
            str(SUBMIT_JCL),
            "--timeout",
            str(rt.get("submit_timeout", 120)),
        ]
        if cursor_file is not None:
            submit_command.extend(("--cursor-file", str(cursor_file)))
        submit_command.append(str(tmp))
        cp = subprocess.run(
            submit_command,
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        if cp.returncode != 0:
            detail = cp.stderr.strip() or cp.stdout.strip()
            raise DspalError(f"JES submission failed: {detail}")

        match = re.search(r"JOB\s+(\d+)", cp.stdout)
        if not match:
            raise DspalError(
                f"cannot parse job number from submit-jcl output: {cp.stdout!r}"
            )
        job = int(match.group(1))

        deadline = time.monotonic() + int(rt.get("completion_timeout", 120))
        last = ""
        while time.monotonic() <= deadline:
            summary_command = [str(JOB_SUMMARY), str(job), "--max-rc", str(max_rc)]
            if cursor_file is not None:
                summary_command.extend(("--cursor-file", str(cursor_file)))
            summary = subprocess.run(
                summary_command,
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=False,
            )
            last = summary.stdout.strip() or summary.stderr.strip()
            if cursor_file is not None and "printer-window:" in last:
                raise DspalError(f"JOB {job}: printer cursor invalid: {last}")
            if summary.returncode == 0:
                return job, summary.stdout
            if "has no END JOB banner" not in last and "was not found" not in last:
                if summary.returncode == 1:
                    raise DspalError(f"JOB {job} failed:\n{summary.stdout.strip()}")
            time.sleep(0.5)

        raise DspalError(
            f"timed out waiting for JOB {job} to complete; last status: {last}"
        )
    finally:
        try:
            tmp.unlink()
        except OSError:
            pass
        if own_cursor_dir is not None:
            shutil.rmtree(own_cursor_dir, ignore_errors=True)


def job_report(job: int, *, cursor_file: Path | None = None) -> str:
    command = [str(DUMP_REPORT), str(job)]
    if cursor_file is not None:
        command.extend(("--cursor-file", str(cursor_file)))
    cp = subprocess.run(
        command,
        cwd=ROOT,
        text=True,
        encoding="latin-1",
        errors="replace",
        capture_output=True,
        check=False,
    )
    if cp.returncode != 0 and not cp.stdout.strip():
        detail = cp.stderr.strip() or f"cannot extract report for JOB {job}"
        raise DspalError(detail)
    return cp.stdout.replace("\r", "")


def probe_deck() -> str:
    return (
        "//DSPALCHK JOB (BCPL),'DSPAL STATUS',CLASS=A,MSGCLASS=A,\n"
        "//             MSGLEVEL=(1,1)\n"
        "//STEP1    EXEC PGM=IEFBR14\n"
    )


def stat_deck(
    config: dict[str, Any], dsns: list[str], redact_password: bool = False
) -> str:
    lines = authenticated_job_card(
        config, "DSPALST", "DSPAL STAT", redact_password=redact_password
    )
    lines.extend(
        [
            "//* QUERY DATA-SET ATTRIBUTES WITH TSO LISTDS LABEL",
            "//STAT     EXEC PGM=IKJEFT01",
            "//SYSTSPRT DD  SYSOUT=*",
            "//SYSTSIN  DD  *",
        ]
    )
    for dsn in dsns:
        lines.append(f" LISTDS '{dsn}' LABEL")
    lines.append("/*")
    return "\n".join(lines) + "\n"


def extract_listds_block(report: str, dsn: str) -> list[str]:
    """Extract one LISTDS result block, preferring the SYSTSPRT occurrence."""
    lines = report.splitlines()
    upper_dsn = dsn.upper()
    candidates: list[int] = []

    for index, line in enumerate(lines):
        if upper_dsn not in line.upper():
            continue
        following = "\n".join(lines[index : index + 16]).upper()
        if any(word in following for word in ("RECFM", "DSORG", "VOLUME")):
            candidates.append(index)

    if not candidates:
        return []

    start = candidates[-1]
    block: list[str] = []
    for line in lines[start : start + 24]:
        text = line.rstrip()
        if block and re.search(r"\bLISTDS\s+'", text.upper()):
            break
        if block and (
            text.startswith("IEF")
            or text.startswith("$HASP")
            or "JES2 JOB STATISTICS" in text
        ):
            break
        block.append(text)

    while block and not block[-1].strip():
        block.pop()
    return block


def dataset_missing(report: str, dsn: str) -> bool:
    upper = report.upper()
    name = dsn.upper()
    patterns = (
        f"\x27{name}\x27 NOT IN CATALOG",
        f"\x22{name}\x22 NOT IN CATALOG",
        f"{name} NOT IN CATALOG",
        f"DATA SET {name} NOT IN CATALOG",
        f"DATASET {name} NOT IN CATALOG",
        f"{name} NOT FOUND",
        f"DATA SET {name} NOT FOUND",
    )
    return any(pattern in upper for pattern in patterns)


def dcb_row(tokens: list[str]) -> dict[str, str] | None:
    """Parse the LISTDS DCB row, normalizing U/** LRECL to zero."""
    if len(tokens) < 4:
        return None

    recfm = tokens[0].upper()
    lrecl_token = tokens[1].upper()
    blksize = tokens[2]
    dsorg = tokens[3].upper()

    if not re.fullmatch(r"[A-Z]+", recfm):
        return None
    if not re.fullmatch(r"\d+", blksize):
        return None
    if not re.fullmatch(r"[A-Z]+", dsorg):
        return None

    if re.fullmatch(r"\d+", lrecl_token):
        lrecl = lrecl_token
    elif recfm == "U" and lrecl_token == "**":
        # Classic TSO LISTDS displays LRECL as ** for undefined-format
        # load libraries.  The manifest represents that non-applicable value
        # as zero, so normalize only this specific case to 0.
        lrecl = "0"
    else:
        return None

    return {
        "recfm": recfm,
        "lrecl": lrecl,
        "blksize": blksize,
        "dsorg": dsorg,
    }


def parse_listds(block: list[str]) -> dict[str, str]:
    """Parse classic TSO LISTDS LABEL output, including RECFM=U libraries."""
    attrs: dict[str, str] = {}

    for index, line in enumerate(block):
        upper = line.upper()

        if "VOLUME" in upper:
            for candidate in block[index + 1 : index + 5]:
                tokens = candidate.strip().split()
                if tokens and re.fullmatch(r"[A-Z0-9]{1,6}", tokens[0].upper()):
                    attrs["volume"] = tokens[0].upper()
                    break

        if "RECFM" in upper and "DSORG" in upper:
            for candidate in block[index + 1 : index + 6]:
                parsed = dcb_row(candidate.split())
                if parsed:
                    attrs.update(parsed)
                    break

    if not {"recfm", "lrecl", "blksize", "dsorg"}.issubset(attrs):
        for candidate in block:
            parsed = dcb_row(candidate.split())
            if parsed:
                attrs.update(parsed)
                break

    return attrs


def managed_inventory(
    config: dict[str, Any]
) -> tuple[int, str, dict[str, dict[str, str] | None]]:
    dsns = [full_dsn(config, spec) for spec in config["datasets"].values()]
    job, _ = submit_and_wait(config, stat_deck(config, dsns), max_rc=8)
    report = job_report(job)

    inventory: dict[str, dict[str, str] | None] = {}
    for logical, spec in config["datasets"].items():
        dsn = full_dsn(config, spec)
        if dataset_missing(report, dsn):
            inventory[logical] = None
            continue

        block = extract_listds_block(report, dsn)
        attrs = parse_listds(block) if block else {}
        if not attrs:
            raise DspalError(
                f"JOB {job}: could not parse LISTDS attributes for existing data set "
                f"{dsn}; run dspal stat {logical} --raw"
            )
        inventory[logical] = attrs

    return job, report, inventory


def format_stat(dsn: str, logical: str | None, job: int, attrs: dict[str, str]) -> None:
    print(f"Dataset:   {dsn}" + (f" ({logical})" if logical else ""))
    fields = [f"Job:{job}"]
    for key, label in (
        ("volume", "Volume"),
        ("dsorg", "DSORG"),
        ("recfm", "RECFM"),
        ("lrecl", "LRECL"),
        ("blksize", "BLKSIZE"),
    ):
        if key in attrs:
            fields.append(f"{label}:{attrs[key]}")
    print("    " + ",  ".join(fields))


def expected_attrs(spec: dict[str, Any]) -> dict[str, str]:
    return {
        "dsorg": str(spec["dsorg"]).upper(),
        "recfm": str(spec["recfm"]).upper(),
        "lrecl": str(int(spec.get("lrecl", 0) or 0)),
        "blksize": str(int(spec.get("blksize", 0) or 0)),
    }


def mismatches(spec: dict[str, Any], actual: dict[str, str]) -> list[str]:
    expected = expected_attrs(spec)
    result: list[str] = []
    for key in ("dsorg", "recfm", "lrecl", "blksize"):
        if actual.get(key, "").upper() != expected[key].upper():
            result.append(
                f"{key.upper()} expected {expected[key]} but found {actual.get(key, '?')}"
            )
    return result


def allocation_clause(config: dict[str, Any], spec: dict[str, Any]) -> str:
    defaults = config.get("allocation_defaults", {})
    unit = str(spec.get("space_unit", defaults.get("space_unit", "TRK"))).upper()
    primary = int(spec.get("primary", defaults.get("primary", 10)))
    secondary = int(spec.get("secondary", defaults.get("secondary", 5)))
    directory = int(spec.get("directory", defaults.get("directory", 20)))
    if spec["type"] in {"pds", "loadlib"}:
        return f"SPACE=({unit},({primary},{secondary},{directory}))"
    return f"SPACE=({unit},({primary},{secondary}))"


def dcb_clause(spec: dict[str, Any]) -> str:
    parts = [
        f"DSORG={str(spec['dsorg']).upper()}",
        f"RECFM={str(spec['recfm']).upper()}",
    ]
    lrecl = int(spec.get("lrecl", 0) or 0)
    if lrecl > 0:
        parts.append(f"LRECL={lrecl}")
    blksize = int(spec.get("blksize", 0) or 0)
    if blksize > 0:
        parts.append(f"BLKSIZE={blksize}")
    return "DCB=(" + ",".join(parts) + ")"


def initbcpl_deck(
    config: dict[str, Any],
    logicals: list[str] | None = None,
    redact_password: bool = False,
) -> str:
    mvs = config["mvs"]
    default_unit = str(mvs["default_unit"]).upper()
    volume = mvs.get("default_volume")
    selected = set(logicals or config["datasets"].keys())

    lines = authenticated_job_card(
        config, "DSPALINI", "DSPAL INITBCPL", redact_password=redact_password
    )
    lines.extend(
        [
            "//* GENERATED BY DSPAL FROM CONFIG/DSPAL.YAML",
            "//* ONLY MISSING MANAGED DATASETS ARE ALLOCATED AFTER PREFLIGHT.",
            "//ALLOC    EXEC PGM=IEFBR14",
        ]
    )

    index = 0
    for logical, spec in config["datasets"].items():
        if logical not in selected:
            continue
        index += 1
        dd = f"D{index:03d}"
        dsn = full_dsn(config, spec)
        dasd_unit = str(spec.get("unit", default_unit)).upper()
        lines.append(f"//* {logical}: {spec['description']}")
        lines.append(f"//{dd:<8} DD  DSN={dsn},")
        lines.append("//             DISP=(NEW,CATLG,DELETE),")
        lines.append(f"//             UNIT={dasd_unit},")
        lines.append(f"//             {allocation_clause(config, spec)},")
        if volume:
            lines.append(f"//             VOL=SER={str(volume).upper()},")
        lines.append(f"//             {dcb_clause(spec)}")

    if index == 0:
        lines.append("//DUMMY    DD  DUMMY")
    return "\n".join(lines) + "\n"


def cmd_info(config: dict[str, Any]) -> int:
    mvs = config["mvs"]
    rt = config["runtime"]
    text = config["text"]

    print(f"Configuration:   {CONFIG.relative_to(ROOT)}")
    print(
        f"Local override:  {LOCAL_CONFIG.relative_to(ROOT)}"
        + (" (loaded)" if LOCAL_CONFIG.exists() else " (not present)")
    )
    print(f"MVS userid:      {mvs['userid']}")
    print(f"Batch userid:    {batch_user(config)}")
    print(
        "Batch password:  "
        + (
            "configured"
            if mvs.get("batch_password") not in (None, "")
            else "not configured"
        )
    )
    print(f"Default HLQ:     {mvs['hlq']}")
    print(f"Default unit:    {mvs['default_unit']}")
    print(f"Default volume:  {mvs.get('default_volume') or 'system allocation'}")
    print(f"Write boundary:  {mvs['write_boundary']}")
    print(f"Docker:          {rt['docker_container']}")
    print(f"JES reader:      {rt['reader_host']}:{rt['reader_port']}")
    print(
        f"Hercules web:    {rt.get('hercules_host', rt['reader_host'])}:"
        f"{rt.get('hercules_port', 8038)}"
    )
    print(
        f"Text:            {text['host_encoding']} -> {text['mvs_encoding']} "
        f"({text['conversion_errors']})"
    )
    print("\nManaged datasets:")
    for logical, spec in config["datasets"].items():
        print(f"  {logical:<9} {full_dsn(config, spec):<26} {spec['description']}")
    return 0


def cmd_status(
    config: dict[str, Any], probe: bool, quiet: bool, show_jcl: bool
) -> int:
    if show_jcl:
        if not probe:
            raise DspalError("status --show-jcl requires --probe")
        if quiet:
            raise DspalError("status --show-jcl cannot be combined with --quiet")
        sys.stdout.write(probe_deck())
        return 0

    status = cheap_status(config)
    cheap_ok = status["container"][0] and status["reader"][0]
    if not quiet:
        print(f"Docker container:  {'up' if status['container'][0] else 'down'}")
        print(f"Hercules:          {'reachable' if status['hercules'][0] else 'unreachable'}")
        print(
            f"JES reader:        {'reachable' if status['reader'][0] else 'unreachable'} "
            f"({status['reader'][1]})"
        )

    if not cheap_ok:
        if not quiet:
            print("MVS/JES2:           unavailable")
        return 1
    if not probe:
        if not quiet:
            print("MVS/JES2:           not probed")
        return 0

    try:
        job, _ = submit_and_wait(config, probe_deck(), max_rc=0)
    except DspalError as exc:
        if not quiet:
            print(f"MVS/JES2:           probe failed ({exc})")
        return 1

    if not quiet:
        print(f"MVS/JES2:           ready (JOB {job})")
    return 0


def load_space_module():
    path = ROOT / "tools" / "datasets" / "dspal-space.py"
    spec = importlib.util.spec_from_file_location("dspal_space", path)
    if spec is None or spec.loader is None:
        raise DspalError("cannot load dspal-space.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cmd_stat(
    config: dict[str, Any], operand: str | None, show_jcl: bool, raw: bool
) -> int:
    if operand is None:
        dsns = [full_dsn(config, spec) for spec in config["datasets"].values()]
        if show_jcl:
            sys.stdout.write(stat_deck(config, dsns, redact_password=True))
            return 0

        require_reader_ready(config)
        job, report, inventory = managed_inventory(config)
        if raw:
            sys.stdout.write(report)
            if not report.endswith("\n"):
                print()
            return 0

        space = load_space_module()
        utilization = space.space_inventory(sys.modules[__name__], config, inventory)
        for logical, spec in config["datasets"].items():
            dsn = full_dsn(config, spec)
            attrs = inventory[logical]
            if attrs is None:
                print(f"Dataset:   {dsn} ({logical})")
                print(f"    Job:{job},  Missing")
            else:
                format_stat(dsn, logical, job, attrs)
                if attrs.get("dsorg") == "PO":
                    space.show_space(utilization.get(logical))
        return 0

    dsn, logical = resolve_dsn(config, operand)
    if show_jcl:
        sys.stdout.write(stat_deck(config, [dsn], redact_password=True))
        return 0

    require_reader_ready(config)
    job, _ = submit_and_wait(config, stat_deck(config, [dsn]), max_rc=8)
    report = job_report(job)
    if raw:
        sys.stdout.write(report)
        if not report.endswith("\n"):
            print()
        return 0

    if dataset_missing(report, dsn):
        raise DspalError(f"data set not found: {dsn}")

    block = extract_listds_block(report, dsn)
    attrs = parse_listds(block) if block else {}
    if not attrs:
        raise DspalError(
            f"JOB {job} completed but LISTDS output for {dsn} could not be parsed; "
            f"retry with: dspal stat {operand} --raw"
        )
    format_stat(dsn, logical, job, attrs)
    if logical and attrs.get("dsorg") == "PO":
        space = load_space_module()
        utilization = space.space_inventory(
            sys.modules[__name__], config, {logical: attrs})
        space.show_space(utilization.get(logical))
    return 0


def cmd_initbcpl(config: dict[str, Any], show_jcl: bool, raw: bool) -> int:
    if show_jcl:
        sys.stdout.write(initbcpl_deck(config, redact_password=True))
        return 0

    require_reader_ready(config)
    preflight_job, report, inventory = managed_inventory(config)

    if raw:
        sys.stdout.write(report)
        if not report.endswith("\n"):
            print()
        return 0

    incompatible: list[str] = []
    missing: list[str] = []
    existing: list[str] = []

    for logical, spec in config["datasets"].items():
        actual = inventory[logical]
        if actual is None:
            missing.append(logical)
            continue

        problems = mismatches(spec, actual)
        if problems:
            incompatible.append(
                f"{logical} {full_dsn(config, spec)}: " + "; ".join(problems)
            )
        else:
            existing.append(logical)

    if incompatible:
        detail = "\n  ".join(incompatible)
        raise DspalError(
            f"initbcpl preflight JOB {preflight_job} found incompatible managed "
            f"data sets:\n  {detail}\nNo allocations were attempted."
        )

    if not missing:
        print(f"initbcpl preflight completed as JOB {preflight_job}")
        print("All managed datasets already exist with compatible attributes.")
        return 0

    job, _ = submit_and_wait(
        config,
        initbcpl_deck(config, logicals=missing, redact_password=False),
        max_rc=0,
    )
    print(f"initbcpl preflight completed as JOB {preflight_job}")
    print(f"initbcpl allocation completed as JOB {job}")
    for logical in existing:
        print(f"  {logical:<9} existing, compatible")
    for logical in missing:
        print(f"  {logical:<9} created {full_dsn(config, config['datasets'][logical])}")
    return 0


def make_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage BCPL project datasets on MVS/TK5."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("info", help="show effective dspal configuration")

    status = sub.add_parser("status", help="check local MVS/TK5 readiness")
    status.add_argument(
        "--probe",
        action="store_true",
        help="submit an IEFBR14 job as an end-to-end JES probe",
    )
    status.add_argument(
        "--quiet", action="store_true", help="suppress normal output; use exit status only"
    )
    status.add_argument(
        "--show-jcl",
        action="store_true",
        help="emit the probe JCL without submitting it (requires --probe)",
    )

    stat = sub.add_parser(
        "stat", help="show MVS attributes; without an operand, show all managed datasets"
    )
    stat.add_argument(
        "dataset",
        nargs="?",
        help="managed logical name (ASM, SOURCE, ...) or MVS DSN; omit for all managed datasets",
    )
    stat_mode = stat.add_mutually_exclusive_group()
    stat_mode.add_argument(
        "--show-jcl",
        action="store_true",
        help="emit LISTDS query JCL without submitting it; batch password is redacted",
    )
    stat_mode.add_argument(
        "--raw",
        action="store_true",
        help="print the complete JES report instead of normalized attributes",
    )

    init = sub.add_parser(
        "initbcpl", help="create missing managed datasets after attribute preflight"
    )
    init_mode = init.add_mutually_exclusive_group()
    init_mode.add_argument(
        "--show-jcl",
        action="store_true",
        help="emit worst-case allocation JCL without preflight; password is redacted",
    )
    init_mode.add_argument(
        "--raw",
        action="store_true",
        help="run only the managed-dataset preflight and print its complete JES report",
    )

    return parser


def main() -> int:
    try:
        args = make_parser().parse_args()
        config = load_config()

        if args.command == "info":
            return cmd_info(config)
        if args.command == "status":
            return cmd_status(config, args.probe, args.quiet, args.show_jcl)
        if args.command == "stat":
            return cmd_stat(config, args.dataset, args.show_jcl, args.raw)
        if args.command == "initbcpl":
            return cmd_initbcpl(config, args.show_jcl, args.raw)
        raise DspalError(f"unimplemented command: {args.command}")
    except (DspalError, OSError, ValueError) as exc:
        print(f"dspal: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
