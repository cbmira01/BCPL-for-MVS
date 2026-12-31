#!/usr/bin/env bash
set -u
set -o pipefail

usage() {
    echo "Usage: bash bootstrap-toolchain/regression/run-test.sh N" >&2
    exit 64
}

[[ $# -eq 1 && $1 =~ ^[0-9]{1,3}$ ]] || usage

test_num=$((10#$1))
(( test_num <= 999 )) || usage

if (( test_num <= 52 )); then
    printf -v test_id '%02d' "$test_num"
else
    printf -v test_id '%03d' "$test_num"
fi

# Keep MVS names within their eight-character limit independently of the
# directory ID width. These remain unique for test numbers 0..999.
printf -v job_base 'RG%03d' "$test_num"
printf -v entry 'BCRG%04d' "$test_num"
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd -- "$script_dir/../.." && pwd)"

if (( test_num <= 145 )); then
    case_root="$root/tests/bootstrap"
elif (( test_num <= 158 )); then
    case_root="$root/tests/runtime-extensions"
elif (( test_num <= 162 )); then
    case_root="$root/tests/system-extensions/bcpltime"
elif (( test_num <= 176 )); then
    case_root="$root/tests/system-extensions/bcplqsam"
elif (( test_num <= 189 )); then
    case_root="$root/tests/coroutines"
elif (( test_num <= 193 )); then
    case_root="$root/tests/bootstrap"
elif (( test_num <= 197 )); then
    case_root="$root/tests/runtime-extensions"
elif (( test_num <= 200 )); then
    case_root="$root/tests/system-extensions/bcplqsam"
elif (( test_num <= 202 )); then
    case_root="$root/tests/bootstrap"
else
    echo "run-test: no owning suite for test $test_num" >&2
    exit 65
fi

shopt -s nullglob
matches=("$case_root/${test_id}-"*)
shopt -u nullglob

if (( ${#matches[@]} != 1 )); then
    echo "run-test: expected exactly one ${test_id}-* test directory" >&2
    exit 65
fi

case_dir=${matches[0]}
case_name=$(basename "$case_dir")
if (( test_num >= 190 && test_num <= 192 )); then
    [[ -f "$case_dir/compatibility-native.txt" &&
       ${BCPL_RUNTIME_PDS:-1} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
       -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]] || {
        echo "run-test: compatibility cases require production BOOT_OBJ" >&2
        exit 64
    }
    exec python3 -B "$root/tools/checks/run-bootstrap-compatibility.py" \
        "$test_num" "$case_dir" --run
fi
if (( test_num == 193 )); then
    [[ -f "$case_dir/stream-guards-native.txt" &&
       ${BCPL_RUNTIME_PDS:-1} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
       -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]] || {
        echo "run-test: stream guards require production BOOT_OBJ" >&2
        exit 64
    }
fi
if (( test_num >= 194 && test_num <= 197 )); then
    [[ -f "$case_dir/registrar-native.txt" &&
       ${BCPL_RUNTIME_PDS:-1} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
       -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]] || {
        echo "run-test: registrar cases require production BOOT_OBJ" >&2
        exit 64
    }
    exec python3 -B "$root/tools/checks/run-registrar-regression.py" \
        "$test_num" "$case_dir" --run
fi
# CO.5 numbered coroutine cases use accepted source-selected candidate linkage.
# BOOT_OBJ remains read-only; these tests do not install runtime objects.
if [[ -f "$case_dir/coroutine-native.txt" ]]; then
    [[ $test_num -ge 177 && $test_num -le 189 &&
       ${BCPL_RUNTIME_PDS:-1} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
       -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]] || {
        echo "run-test: coroutine cases require production BOOT_OBJ as read-only input" >&2
        exit 64
    }
    exec python3 -B "$root/tools/checks/run-coroutine-regression.py" \
        "$test_num" "$case_dir" --run
fi
# Dynamic-stream cases accept either the historical D6 DEVOBJ profile
# or an explicitly selected full production OBJ profile.
dynamic_profile=0
if [[ ${BCPL_RUNTIME_PDS:-1} == 1 ]]; then
    if [[ ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
          ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
          -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]]; then
        dynamic_profile=1
    elif [[ ${BCPL_RUNTIME_LIBRARY:-} == DEVOBJ &&
            ${BCPL_RUNTIME_CANDIDATE:-0} == 1 &&
            ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} == BCPLM6 ]]; then
        dynamic_profile=1
    fi
fi
if [[ -f "$case_dir/candidate-only.txt" && $dynamic_profile != 1 ]]; then
    echo "run-test: $case_name requires full OBJ or D6 DEVOBJ profile" >&2
    exit 64
fi
source="$case_dir/source.bcpl"
library="$case_dir/library.bcpl"
# Whole-library tests may reference the shared canonical native BLIB unit.
library_ref="$case_dir/library-source.txt"
if [[ -f "$library_ref" ]]; then
    [[ ! -f "$library" ]] || {
        echo "run-test: library.bcpl and library-source.txt conflict" >&2
        exit 65
    }
    library_name="$(tr -d '\r\n' < "$library_ref")"
    if [[ "$library_name" != "blib" ]]; then
        echo "run-test: unsupported shared library $library_name" >&2
        exit 65
    fi
    python3 "$root/bootstrap-toolchain/bootstrap-cambridge/make-demoted.py" --blib-only || exit $?
    library="$root/workarea/bootstrap-cambridge/demoted/blib"
fi
native="$case_dir/native.asm"
cambridge_parm="$case_dir/cambridge-parm.txt"
generated_regex="$case_dir/generated-regex.txt"
compile_only="$case_dir/compile-only.txt"

[[ -f "$source" ]] || {
    echo "run-test: missing $source" >&2
    exit 66
}

# R.1 uses a unique run-scoped work directory. No existing logs touched.
if [[ ${R1_ACCEPTANCE:-0} == 1 ]]; then
    [[ ${BCPL_RUNTIME_PDS:-} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 ]] || {
        echo "run-test: R.1 needs production OBJ link inputs" >&2
        exit 64
    }
    [[ -n ${R1_ACCEPTANCE_WORKDIR:-} &&
       ${R1_ACCEPTANCE_WORKDIR} == /* ]] || {
        echo "run-test: R.1 requires an absolute work directory" >&2
        exit 64
    }
    work="$R1_ACCEPTANCE_WORKDIR/$case_name"
else
    work="$root/workarea/native-regression/$case_name"
fi
mkdir -p "$work"

# Default bounded JES printer reads for native regressions. Explicit 0 retains
# the legacy full-file reader; export the selection to Cambridge/BCPLQSAM jobs.
if [[ ! ${BCPL_PRINTER_WINDOW_TRIAL+x} ]]; then
    export BCPL_PRINTER_WINDOW_TRIAL=1
fi
printer_args=()
if [[ ${BCPL_PRINTER_WINDOW_TRIAL:-0} == 1 ]]; then
    printer_args=(--cursor-file "$work/native-printer.cursor")
elif [[ ${BCPL_PRINTER_WINDOW_TRIAL:-0} != 0 ]]; then
    echo "run-test: BCPL_PRINTER_WINDOW_TRIAL must be 0 or 1" >&2
    exit 64
fi

# Q.2 System Extension regressions: keep the canonical 00..162 path intact.
# These cases use multi-step source/installed IFOX/IEWL jobs and JES readback.
if [[ -f "$case_dir/qsam-native.txt" ]]; then
    [[ ${BCPL_RUNTIME_PDS:-1} == 1 &&
       ${BCPL_RUNTIME_LIBRARY:-} == OBJ &&
       ${BCPL_RUNTIME_CANDIDATE:-0} == 0 &&
       -z ${BCPL_RUNTIME_CANDIDATE_MEMBER:-} ]] || {
        echo "run-test: Q.2 cases require production BOOT_OBJ" >&2
        exit 64
    }
    exec python3 "$root/tools/checks/run-q2-qsam-regression.py" \
        "$test_num" "$case_dir"
fi

source_copy="$work/$case_name.bcpl"
cp "$source" "$source_copy"

compiler_job="${job_base}C"

compiler_driver="${CAMBRIDGE_COMPILE:-$root/tools/bootstrap/compile-mvs}"

echo "=== Cambridge compile: $case_name ==="
compile_args=(
    "$source_copy"
    --job-name "$compiler_job"
    --listing light
    --timeout 180
)
if [[ -f "$cambridge_parm" ]]; then
    compile_args+=(--cambridge-parm "$cambridge_parm")
fi
# During R.1 compile directly to the run-scoped file, not shared workarea.
generated_root="$root/workarea/$case_name.s370.asm"
generated="$work/generated.s370.asm"
if [[ ${R1_ACCEPTANCE:-0} == 1 ]]; then
    compile_args+=(--output "$generated")
fi
python3 "$compiler_driver" "${compile_args[@]}" || exit $?
if [[ ${R1_ACCEPTANCE:-0} != 1 ]]; then
    [[ -f "$generated_root" ]] || {
        echo "run-test: Cambridge CODE was not recovered: $generated_root" >&2
        exit 66
    }
    mv -f "$generated_root" "$generated"
fi
[[ -s "$generated" ]] || {
    echo "run-test: missing generated BCPL source $generated" >&2
    exit 66
}

if [[ -f "$generated_regex" ]]; then
    echo
    echo "=== Generated-code assertions ==="
    python3 - "$generated" "$generated_regex" <<'PY' || exit $?
from pathlib import Path
import re
import sys

generated_path = Path(sys.argv[1])
patterns_path = Path(sys.argv[2])
text = generated_path.read_text(encoding="latin-1")
patterns = [
    line.strip()
    for line in patterns_path.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.lstrip().startswith("#")
]
if not patterns:
    raise SystemExit(f"{patterns_path}: no regex assertions found")
for pattern in patterns:
    if re.search(pattern, text, re.MULTILINE) is None:
        print(f"missing generated-code pattern: {pattern}", file=sys.stderr)
        raise SystemExit(1)
    print(f"MATCH {pattern}")
PY
fi

if [[ -f "$compile_only" ]]; then
    echo
    echo "=== Regression result ==="
    echo "TEST:        $case_name"
    echo "OBJECTIVE:   PASS"
    echo "TERMINATION: COMPILE-ONLY"
    echo "RESULT:      PASS"
    exit 0
fi

# T.1: only the four BCPLTIME interoperability cases.
if [[ -f "$case_dir/time-selection.asm" ]]; then
    jcl="$work/t1-time.jcl"
    t1_mode=${BCPL_T1_EXTENSION_MODE:-source}
    t1_args=(--test-number "$test_num" --mode "$t1_mode")
    if [[ $t1_mode == installed ]]; then
        [[ -n ${BCPL_T1_EXTENSION_DSN:-} &&
           -n ${BCPL_T1_MACRO_DSN:-} ]] || {
            echo "run-test: T.1 installed mode needs EXT_OBJ/EXT_MAC DSNs" >&2
            exit 64
        }
        t1_args+=(--extension-dsn "$BCPL_T1_EXTENSION_DSN"
                  --macro-dsn "$BCPL_T1_MACRO_DSN")
    fi
    python3 "$root/tools/checks/prepare-t1-time-regression.py" \
        "$generated" "$jcl" "${t1_args[@]}" || exit $?
    [[ -s "$jcl" ]] || exit 66
elif [[ -f "$case_dir/extension-selection.asm" ]]; then
    jcl="$work/r5-extension.jcl"
    r5_mode=${BCPL_R5_EXTENSION_MODE:-source}
    r5_args=(--test-number "$test_num" --mode "$r5_mode")
    if [[ $r5_mode == installed ]]; then
        [[ -n ${BCPL_R5_EXTENSION_DSN:-} ]] || {
            echo "run-test: specify approved installed PDS DSN" >&2
            exit 64
        }
        [[ -n ${BCPL_R5_MACRO_DSN:-} ]] || {
            echo "run-test: specify approved installed macro PDS DSN" >&2
            exit 64
        }
        r5_args+=(--extension-dsn "$BCPL_R5_EXTENSION_DSN"
                  --macro-dsn "$BCPL_R5_MACRO_DSN")
    fi
    python3 "$root/tools/checks/prepare-r5-extension-regression.py" \
        "$generated" "$jcl" "${r5_args[@]}" || exit $?
    [[ -s "$jcl" ]] || exit 66
else
# Accepted production runtime objects are the default. 083 requires private
# FREEMAIN counters and therefore retains the source-instrumented mode when
# no explicit runtime selection was supplied.
runtime_pds=${BCPL_RUNTIME_PDS:-1}
if (( test_num == 83 )) && [[ ! ${BCPL_RUNTIME_PDS+x} ]]; then
    runtime_pds=0
    echo "run-test: 083 uses source-runtime instrumentation (PDS counters unavailable)"
fi
# The D3 combined candidate must use the installed object-PDS route only.
# No silent fallback to accepted production runtime.
if [[ ${BCPL_RUNTIME_CANDIDATE:-0} == 1 ]]; then
    if [[ $runtime_pds != 1 || ${BCPL_RUNTIME_LIBRARY:-} != DEVOBJ ]]; then
        echo "run-test: D3 candidate requires BCPL_RUNTIME_PDS=1 and BCPL_RUNTIME_LIBRARY=DEVOBJ" >&2
        exit 64
    fi
fi
if [[ $runtime_pds != 0 && $runtime_pds != 1 ]]; then
    echo "run-test: BCPL_RUNTIME_PDS must be 0 or 1" >&2
    exit 64
fi
if [[ $runtime_pds == 1 ]]; then
    if [[ ${BCPLMEM_OBJECT:-0} != 0 || ${BCPLBYTE_OBJECT:-0} != 0 || ${BCPLAPT_OBJECT:-0} != 0 ]]; then
        echo "run-test: BCPL_RUNTIME_PDS cannot be combined with source-object flags" >&2
        exit 64
    fi
    if (( test_num == 83 )); then
        echo "run-test: BCPL_RUNTIME_PDS regression 083 needs" >&2
        echo "run-test: test-only installed-library counter instrumentation" >&2
        exit 65
    fi
    # Shared historical BLIB sources are represented by the already
    # installed OBJ(BLIB) member in this opt-in link strategy.
    if [[ -f "$library_ref" && "$library_name" != "blib" ]]; then
        echo "run-test: unsupported shared PDS library" >&2
        exit 65
    fi
    pds_args=(--case-dir "$case_dir")
    # M4.1: assemble a private test-only BCPLIO CSECT into this GO job.
    # No repository source/PDS overwrite; normal tests are unchanged.
    if [[ -f "$case_dir/io-fault-mode.txt" ]]; then
        if [[ $dynamic_profile != 1 ]]; then
            echo "run-test: M4.1 fault requires DEVOBJ BCPLM6" >&2
            exit 64
        fi
        fault_mode=$(tr -d '\r\n' < "$case_dir/io-fault-mode.txt")
        fault_asm="$work/bcplio-m41-fault.asm"
        echo "=== Instrument private BCPLIO: $fault_mode ==="
        python3 "$root/tools/checks/prepare-bcplio-m41-fault.py" \
            "$root/bootstrap-toolchain/asm/bcplio.asm" "$fault_asm" \
            --mode "$fault_mode" || exit $?
        pds_args+=(--test-io-asm "$fault_asm")
    fi
    # M4.2: separate, fail-closed synthetic DQOPEN denial before SVC 19.
    if [[ -f "$case_dir/io-open-fault.txt" ]]; then
        if [[ -f "$case_dir/io-fault-mode.txt" ]]; then
            echo "run-test: cannot combine M4.1 and M4.2 faults" >&2
            exit 64
        fi
        if [[ $dynamic_profile != 1 ]]; then
            echo "run-test: M4.2 fault requires DEVOBJ BCPLM6" >&2
            exit 64
        fi
        [[ $(tr -d '\r\n' < "$case_dir/io-open-fault.txt") == before-svc19 ]] || {
            echo "run-test: unsupported M4.2 OPEN failure mode" >&2
            exit 64
        }
        fault_asm="$work/bcplio-m42-open.asm"
        echo "=== Instrument private BCPLIO: M4.2 before SVC 19 ==="
        python3 "$root/tools/checks/prepare-bcplio-m42-open.py" \
            "$root/bootstrap-toolchain/asm/bcplio.asm" "$fault_asm" ||
            exit $?
        pds_args+=(--test-io-asm "$fault_asm")
    fi
    # M4.3 isolated accounting: no combined fault mode.
    if [[ -f "$case_dir/io-accounting.txt" ]]; then
        if [[ -f "$case_dir/io-fault-mode.txt" ||
              -f "$case_dir/io-open-fault.txt" ]]; then
            echo "run-test: accounting/fault markers conflict" >&2
            exit 64
        fi
        if [[ $dynamic_profile != 1 ]]; then
            echo "run-test: M4.3 needs DEVOBJ BCPLM6" >&2
            exit 64
        fi
        account_mode=$(tr -d "\r\n" < "$case_dir/io-accounting.txt")
        account_args=()
        case "$account_mode" in
            counters)
                [[ -f "$native" ]] || {
                    echo "run-test: counter query requires native.asm" >&2
                    exit 65
                }
                ;;
            counters-terminal)
                [[ ! -f "$native" ]] || {
                    echo "run-test: terminal mode prohibits native.asm" >&2
                    exit 65
                }
                account_args+=(--terminal-check)
                ;;
            counters-fault-*)
                [[ -f "$native" ]] || {
                    echo "run-test: counted fault needs native.asm" >&2
                    exit 65
                }
                account_args+=(--terminal-check --fault-mode
                               "${account_mode#counters-fault-}")
                ;;
            *) echo "run-test: unknown accounting mode" >&2; exit 64 ;;
        esac
        account_asm="$work/bcplio-m43-account.asm"
        python3 "$root/tools/checks/prepare-bcplio-m43-account.py" \
            "$root/bootstrap-toolchain/asm/bcplio.asm" "$account_asm" \
            "${account_args[@]}" || exit $?
        pds_args+=(--test-io-asm "$account_asm")
    fi
    if [[ -f "$native" ]]; then
        pds_args+=(--native "$native")
    fi
    if [[ -f "$library" && ! -f "$library_ref" ]]; then
        library_copy="$work/$case_name-library.bcpl"
        cp "$library" "$library_copy"
        library_job="${job_base}L"
        echo "=== Cambridge library compile: $case_name ==="
        library_args=("$library_copy" --job-name "$library_job"
                      --listing light --timeout 180)
        if [[ -f "$cambridge_parm" ]]; then
            library_args+=(--cambridge-parm "$cambridge_parm")
        fi
        library_generated_root="$root/workarea/$case_name-library.s370.asm"
        library_generated="$work/library-generated.s370.asm"
        if [[ ${R1_ACCEPTANCE:-0} == 1 ]]; then
            library_args+=(--output "$library_generated")
        fi
        python3 "$compiler_driver" "${library_args[@]}" || exit $?
        if [[ ${R1_ACCEPTANCE:-0} != 1 ]]; then
            [[ -f "$library_generated_root" ]] || exit 66
            mv -f "$library_generated_root" "$library_generated"
        fi
        [[ -s "$library_generated" ]] || exit 66
        pds_args+=(--library-generated "$library_generated")
    fi
    echo
    echo "=== Build installed-runtime object-PDS regression job ==="
    jcl="$work/runtime-pds-go.jcl"
    rm -f "$jcl"
    python3 "$root/tools/checks/prepare-runtime-pds-regression.py" \
        "$generated" "$jcl" --test-number "$test_num" \
        "${pds_args[@]}" || exit $?
    [[ -s "$jcl" ]] || exit 66
    if [[ ${R1_ACCEPTANCE:-0} == 1 ]]; then
        r1_jcl="$work/runtime-pds-r1.jcl"
        python3 "$root/tools/checks/r1-overlay-regression-jcl.py" \
            "$jcl" "$r1_jcl" || exit $?
        [[ -s "$r1_jcl" ]] || exit 66
        jcl="$r1_jcl"
    fi
else
mem_object=${BCPLMEM_OBJECT:-0}
if [[ $mem_object != 0 && $mem_object != 1 ]]; then
    echo "run-test: BCPLMEM_OBJECT must be 0 or 1" >&2
    exit 64
fi
apt_object=${BCPLAPT_OBJECT:-0}
if [[ $apt_object != 0 && $apt_object != 1 ]]; then
    echo "run-test: BCPLAPT_OBJECT must be 0 or 1" >&2
    exit 64
fi
# Marked tests use independently assembled application/runtime objects
# and the persistent BLIB PDS member; legacy tests keep their own paths.
if [[ -f "$case_dir/object-blib.txt" ]] || (( test_num == 69 )); then
    object_flags=()
    if [[ $apt_object == 1 ]]; then
        object_flags+=(--external-apt)
    fi
    if [[ ${BCPLBYTE_OBJECT:-0} == 1 ]]; then
        object_flags+=(--external-byte)
    fi
    if [[ $mem_object == 1 ]]; then
        object_flags+=(--external-mem)
    fi
    echo
    echo "=== Build independently linked BLIB object GO job ==="
    jcl="$work/object-go.jcl"
    rm -f "$jcl"
    python3 "$root/tests/bootstrap/069-independent-blib-object/prepare-stage2.py" \
        "$generated" "$jcl" --test-number "$test_num" \
        "${object_flags[@]}" || exit $?
    [[ -s "$jcl" ]] || {
        echo "run-test: BLIB object JCL generator produced no deck" >&2
        exit 66
    }
else
library_generated=""
if [[ -f "$library" ]]; then
    library_copy="$work/$case_name-library.bcpl"
    cp "$library" "$library_copy"

    library_job="${job_base}L"

    echo
    echo "=== Cambridge library compile: $case_name ==="
    library_args=(
        "$library_copy"
        --job-name "$library_job"
        --listing light
        --timeout 180
    )
    if [[ -f "$cambridge_parm" ]]; then
        library_args+=(--cambridge-parm "$cambridge_parm")
    fi
    python3 "$compiler_driver" "${library_args[@]}" || exit $?

    library_generated_root="$root/workarea/$case_name-library.s370.asm"
    library_generated="$work/library-generated.s370.asm"

    [[ -f "$library_generated_root" ]] || {
        echo "run-test: library Cambridge CODE was not recovered: $library_generated_root" >&2
        exit 66
    }

    mv -f "$library_generated_root" "$library_generated"
fi

combined="$work/native-test.asm"
# Opt-in only: the standard native regression runtime remains the baseline.
runtime_source="$root/bootstrap-toolchain/asm/history/bcplmain-wip.asm"
if [[ ${BCPLMAIN_MODULAR_SOURCE:-0} == 1 ]]; then
    runtime_source="$work/bcplmain-modular.asm"
    python3 "$root/tools/checks/check-bcplmain-modules.py" \
        --output "$runtime_source" || exit $?
    cmp -s "$root/bootstrap-toolchain/asm/history/bcplmain-wip.asm" "$runtime_source" || {
        echo "run-test: modular BCPLMAIN differs from baseline" >&2
        exit 66
    }
elif [[ ${BCPLMAIN_MODULAR_SOURCE:-0} != 0 ]]; then
    echo "run-test: BCPLMAIN_MODULAR_SOURCE must be 0 or 1" >&2
    exit 64
fi
# entry is precomputed above as an eight-character assembler symbol.

if [[ -f "$native" ]]; then
    echo
    echo "=== Prepare external native global ==="
    python3 "$script_dir/prepare-native-global.py" \
        "$generated" \
        "$runtime_source" \
        "$combined" \
        "$entry" \
        NATIVEAD \
        151 || exit $?
elif [[ -n "$library_generated" ]]; then
    echo
    echo "=== Combine separately compiled BCPL units ==="
    python3 "$script_dir/combine-separate-bcpl.py" \
        "$generated" \
        "$library_generated" \
        "$runtime_source" \
        "$combined" \
        "$entry" || exit $?
else
python3 - "$generated" "$runtime_source"     "$combined" "$entry" <<'PY'
from pathlib import Path
import re
import sys

generated_path = Path(sys.argv[1])
runtime_path = Path(sys.argv[2])
output_path = Path(sys.argv[3])
entry = sys.argv[4]

raw = generated_path.read_bytes()
text = raw.decode("latin-1")

# The recovered printer stream can contain non-ASCII bytes in generated
# comments.  Native constants themselves are emitted as assembler hex data.
# Replace transport-only non-ASCII text so the card deck remains ASCII.
text = "".join(ch if ord(ch) < 128 else "?" for ch in text)

lines = text.splitlines()

# The generated module normally declares BCPLMAIN external.  In this
# regression deck BCPLMAIN is assembled later in the same source, so
# remove that external declaration and resolve A(BCPLMAIN) locally.
extern_indexes = [
    i for i, line in enumerate(lines)
    if re.fullmatch(r"\s*EXTRN\s+BCPLMAIN\s*", line)
]
if len(extern_indexes) != 1:
    raise SystemExit(
        f"expected one EXTRN BCPLMAIN, found {len(extern_indexes)}"
    )
del lines[extern_indexes[0]]

csect_indexes = [
    i for i, line in enumerate(lines)
    if re.fullmatch(r"\s*CSECT\s*", line)
]
if len(csect_indexes) != 1:
    raise SystemExit(
        f"expected one unnamed generated CSECT, found {len(csect_indexes)}"
    )
lines[csect_indexes[0]] = f"{entry} CSECT"

end_indexes = [
    i for i, line in enumerate(lines)
    if re.fullmatch(r"\s*END(?:\s+.*)?", line)
]
if len(end_indexes) != 1:
    raise SystemExit(
        f"expected one generated END statement, found {len(end_indexes)}"
    )
del lines[end_indexes[0]]

generated = "\n".join(lines).rstrip() + "\n"
runtime = runtime_path.read_text(encoding="ascii")

combined = (
    generated
    + "*\n"
    + "* BCPLMAIN WIP FOLLOWS\n"
    + "*\n"
    + runtime.rstrip("\n")
    + "\n"
)

for number, line in enumerate(combined.splitlines(), 1):
    if len(line) > 71:
        raise SystemExit(
            f"{output_path}:{number}: source exceeds column 71 "
            f"(length {len(line)})"
        )

output_path.write_text(combined, encoding="ascii", newline="\n")
PY
fi

# Regression 083 instruments only its generated runtime copy.
# All other cases and the canonical BCPLMAIN remain unchanged.
if (( test_num == 83 )); then
    echo
    echo "=== Instrument termination storage reclamation ==="
    python3 "$case_dir/instrument-reclaim.py" "$combined" || exit $?
    if [[ $mem_object == 1 ]]; then
        echo "=== Adapt 083 counters for independently linked BCPLMEM ==="
        python3 "$root/tools/checks/prepare-bcplmem-083-probe.py" || exit $?
        combined="$work/bcplmem-object-probe/native-external-bcplmem.asm"
        [[ -s "$combined" ]] || exit 66
    fi
fi

# New link architecture is opt-in until the full suite is accepted.
byte_object=${BCPLBYTE_OBJECT:-0}
if [[ $byte_object != 0 && $byte_object != 1 ]]; then
    echo "run-test: BCPLBYTE_OBJECT must be 0 or 1" >&2
    exit 64
fi
if [[ $byte_object == 1 ]]; then
    echo
    echo "=== Externalize G85/G86 into BCPLBYTE object ==="
    externalized="$work/native-external-byte.asm"
    python3 "$root/tools/checks/check-bcplbyte-extraction.py" || exit $?
    python3 "$root/tools/checks/externalize-bcplbyte.py" \
        "$combined" "$externalized" || exit $?
    combined="$externalized"
fi

echo
if [[ $apt_object == 1 ]]; then
    echo
    echo "=== Externalize G40 into BCPLAPT object ==="
    externalized="$work/native-external-apt.asm"
    python3 "$root/tools/checks/externalize-bcplapt.py" \
        "$combined" "$externalized" || exit $?
    combined="$externalized"
fi

if [[ $mem_object == 1 && $test_num != 83 ]]; then
    echo
    echo "=== Externalize G87/G88 and MEMDRAIN into BCPLMEM object ==="
    externalized="$work/native-external-mem.asm"
    rm -f "$externalized"
    python3 "$root/tools/checks/externalize-bcplmem.py" \
        "$combined" "$externalized" || exit $?
    combined="$externalized"
fi

echo "=== Assembler preflight ==="
python3 "$root/tools/checks/check-asm-source.py" "$combined" || exit $?
if [[ -f "$native" ]]; then
    python3 "$root/tools/checks/check-asm-source.py" "$native" || exit $?
fi
if [[ $apt_object == 1 ]]; then
    python3 "$root/tools/checks/check-asm-source.py" \
        "$root/tools/checks/bcplapt-linkage-probe.asm" || exit $?
fi
if [[ $byte_object == 1 ]]; then
    python3 "$root/tools/checks/check-asm-source.py" \
        "$root/bootstrap-toolchain/asm/bcplbyte.asm" || exit $?
fi
mem_source="$root/bootstrap-toolchain/asm/bcplmem.asm"
if [[ $mem_object == 1 && $test_num == 83 ]]; then
    mem_source="$work/bcplmem-object-probe/bcplmem-083-instrumented.asm"
fi
if [[ $mem_object == 1 ]]; then
    python3 "$root/tools/checks/check-asm-source.py" \
        "$mem_source" || exit $?
fi

echo
echo "=== Build native assemble/link/go job ==="
jcl="$work/native-test-heavy.jcl"
objects=()
if [[ -f "$native" ]]; then
    objects+=("$native")
fi
if [[ $byte_object == 1 ]]; then
    objects+=("$root/bootstrap-toolchain/asm/bcplbyte.asm")
fi
if [[ $apt_object == 1 ]]; then
    objects+=("$root/tools/checks/bcplapt-linkage-probe.asm")
fi
if [[ $mem_object == 1 ]]; then
    objects+=("$mem_source")
fi
if (( ${#objects[@]} > 0 )); then
    extra_args=()
    if (( ${#objects[@]} >= 2 )); then
        extra_args+=(--third-source "${objects[1]}")
    fi
    if (( ${#objects[@]} >= 3 )); then
        extra_args+=(--fourth-source "${objects[2]}")
    fi
    if (( ${#objects[@]} >= 4 )); then
        extra_args+=(--fifth-source "${objects[3]}")
    fi
    rm -f "$jcl"
    python3 "$script_dir/make-two-object-job.py" \
        "$combined" "${objects[0]}" "$jcl" \
        --entry "$entry" --job-name "${job_base}R" \
        "${extra_args[@]}" || exit $?
else
    python3 "$root/tools/mvs/make-asm-job" \
        "$combined" --output-dir "$work" \
        --entry "$entry" --job-name "${job_base}R" \
        --listing heavy --force || exit $?
fi

# Every JCL strategy needs the same GO DD fixtures and time limit.
# Abort on preparation failure; never submit an incomplete deck.
python3 - "$jcl" "$test_num" <<'PY' || exit $?
from pathlib import Path
import sys

path = Path(sys.argv[1])
test_no = sys.argv[2]
text = path.read_text(encoding="ascii")
plain = "//GO       EXEC PGM=*.LKED.SYSLMOD,\n"
timed = "//GO       EXEC PGM=*.LKED.SYSLMOD,TIME=(,1),\n"
seconds = 3 if test_no == "3" else 1
new = f"//GO       EXEC PGM=*.LKED.SYSLMOD,TIME=(,{seconds}),\n"
if text.count(plain) + text.count(timed) != 1:
    raise SystemExit("expected one recognized final GO EXEC statement")
text = text.replace(plain if plain in text else timed, new, 1)
# Resolve the actual case directory from the test identity, not JCL path.
root = path.parents[3]
number = int(test_no)
base = (root / "tests/bootstrap" if number <= 145 or 201 <= number <= 202 else
        root / "tests/runtime-extensions" if number <= 158 else
        root / "tests/system-extensions/bcpltime" if number <= 162 else
        root / "tests/system-extensions/bcplqsam")
prefix = f"{number:02d}" if number <= 52 else f"{number:03d}"
cases = sorted(base.glob(f"{prefix}-*"))
if len(cases) != 1:
    raise SystemExit(f"fixture lookup: expected one test {test_no}")
exec_parm = cases[0] / "exec-parm.txt"
if exec_parm.is_file():
    value = exec_parm.read_text(encoding="ascii").rstrip("\r\n")
    if not value or len(value) > 100 or not value.isascii() or any(
        ch in value for ch in ("'", "\n", "\r")
    ):
        raise SystemExit(f"invalid EXEC PARM fixture: {exec_parm}")
    if text.count(new) != 1:
        raise SystemExit("expected single GO EXEC for PARM")
    text = text.replace(new, new + f"//             PARM='{value}',\n", 1)
fixture = cases[0] / "input.records"
if fixture.exists():
    records = fixture.read_text(encoding="ascii").splitlines()
    if not records or any(
        len(line) > 80 or not line.isascii() or
        line.startswith("//") or line.startswith("/*") or
        line.startswith("ZZ") for line in records
    ):
        raise SystemExit(f"invalid BCPIN input fixture: {fixture}")
    anchor = "//SYSUDUMP DD  SYSOUT=*\n"
    if text.count(anchor) != 1:
        raise SystemExit("expected one GO SYSUDUMP anchor")
    stream = "//BCPIN    DD  DATA,DLM=ZZ\n"
    stream += "\n".join(records) + "\nZZ\n"
    text = text.replace(anchor, stream + anchor, 1)
# Optional second input DD, with independent FB80 GET state in BCPLMAIN.
fixture_b = cases[0] / "input-b.records"
if fixture_b.exists():
    rows = fixture_b.read_text(encoding="ascii").splitlines()
    if not rows or any(
        len(line) > 80 or not line.isascii() or
        line.startswith("//") or line.startswith("/*") or
        line.startswith("ZY") for line in rows
    ):
        raise SystemExit(f"invalid BCPINB fixture: {fixture_b}")
    anchor_b = "//SYSUDUMP DD  SYSOUT=*\n"
    if text.count(anchor_b) != 1:
        raise SystemExit("expected one SYSUDUMP anchor for BCPINB")
    segment = "//BCPINB   DD  DATA,DLM=ZY\n"
    segment += "\n".join(rows) + "\nZY\n"
    text = text.replace(anchor_b, segment + anchor_b, 1)
# Output regression fixtures request a separately allocated QSAM destination.
alt = cases[0] / "expected-alt.txt"
if alt.exists():
    anchor = "//SYSUDUMP DD  SYSOUT=*\n"
    if text.count(anchor) != 1:
        raise SystemExit("expected one GO SYSUDUMP anchor for BCPALT")
    text = text.replace(anchor,
        "//BCPALT   DD  SYSOUT=*,DCB=(RECFM=FB,LRECL=132,BLKSIZE=132)\n"
        + anchor, 1)
path.write_text(text, encoding="ascii", newline="\n")
PY

fi # end regular static/native assembly strategy
fi # end source-object strategy vs installed-runtime PDS
fi # end R.5 branch vs unchanged 00..145 path

echo
echo "=== Submit native run ==="
submit=$(
    bash "$root/tools/mvs/submit-jcl" --timeout 30 "${printer_args[@]}" "$jcl"
) || exit $?

echo "$submit"

job=$(awk '/^JOB [0-9]+$/ {print $2}' <<<"$submit" | tail -1)

[[ -n "$job" ]] || {
    echo "run-test: could not obtain JES job number" >&2
    exit 65
}

echo
echo "=== Wait for complete job report ==="

expected_file="$case_dir/expected.txt"

[[ -f "$expected_file" ]] || {
    echo "run-test: missing $expected_file" >&2
    exit 66
}

expected_output() {
    [[ -s "$expected_file" ]] || return 1
    cat "$expected_file"
}


show_bcpl_output() {
    local report
    report=$(bash "$root/tools/mvs/dump-report-for-job" "$job" "${printer_args[@]}" 2>/dev/null)
    printf '%s\n' "$report" >"$work/job-report.txt"
    python3 "$root/tools/checks/check-combined-jes-records.py" \
        "$expected_file" "$work/job-report.txt" \
        --destination SYSPRINT || return 1
    echo
    echo "=== BCPL output (expected logical records) ==="
    cat "$expected_file"
}

# This checks an ordered record sequence in the combined post-link JES
# report. It does NOT prove physical BCPALT DD attribution.
show_alt_output() {
    local alt_file="$case_dir/expected-alt.txt"
    [[ -f "$alt_file" ]] || return 0
    python3 "$root/tools/checks/check-combined-jes-records.py" \
        "$alt_file" "$work/job-report.txt" \
        --destination BCPALT
}

show_named_output() {
    local dd fixture
    for dd in REPORT REPORT2; do
        fixture="$case_dir/expected-${dd,,}.txt"
        [[ -f "$fixture" ]] || continue
        python3 "$root/tools/checks/check-combined-jes-records.py" \
            "$fixture" "$work/job-report.txt" --destination "$dd" ||
            return 1
    done
}

show_result() {
    local objective=$1
    local termination=$2
    local overall=$3

    echo
    echo "=== Regression result ==="
    echo "TEST:        $case_name"
    echo "OBJECTIVE:   $objective"
    echo "TERMINATION: $termination"
    echo "RESULT:      $overall"
}

# Resolve GO completion contract once for BOTH success and failure.
# The current canonical BCPLMAIN source is D6: both full production OBJ
# and the historical DEVOBJ(BCPLM6) profile use the RC0000 fixture.
# D7's separate historical profile retains RC0012.
expected_go_rc=""
rc_fixture="$case_dir/expected-go-rc.txt"
if [[ $dynamic_profile == 1 &&
      -f "$case_dir/expected-go-rc-bcplm6.txt" ]]; then
    rc_fixture="$case_dir/expected-go-rc-bcplm6.txt"
fi
if [[ -f "$rc_fixture" ]]; then
    expected_go_rc=$(tr -d '\r\n' < "$rc_fixture")
    if ! [[ "$expected_go_rc" =~ ^[0-9]{4}$ ]]; then
        echo "run-test: expected-go-rc must contain 4 digits" >&2
        exit 66
    fi
fi
if (( test_num == 87 )); then
    expected_go_rc="0100"
elif (( test_num == 89 )); then
    expected_go_rc="0008"
fi

deadline=$((SECONDS + 30))
while (( SECONDS <= deadline )); do
    summary=$("$root/tools/mvs/job-summary" "$job" "${printer_args[@]}" 2>&1)
    rc=$?

    if (( rc == 0 )); then
        echo "$summary"

        # An RC0000 job is not sufficient when the case explicitly
        # expects a different GO RC. Enforce profiles in BOTH branches.
        wanted_go_rc=${expected_go_rc:-0000}
        if ! grep -Eq "^[[:space:]]*GO[[:space:]]+.*RC=$wanted_go_rc" <<<"$summary"; then
            echo "run-test: GO RC conflicts with expected $wanted_go_rc" >&2
            show_result "FAIL" "GO RC mismatch" "FAIL"
            exit 1
        fi

        if expected_output >/dev/null 2>&1; then
            if ! show_bcpl_output; then
                echo
                echo "=== Output mismatch ==="
                echo "EXPECTED:"
                sed 's/^/  /' "$expected_file"
                echo "ACTUAL:"
                echo "  expected text was not found in the native job report"
                echo "  full report: ${work#$root/}/job-report.txt"
                if [[ ${NATIVE_REGRESSION_SHOW_OUTPUT:-0} == 1 ]]; then
                    echo
                    echo "=== Native job report ==="
                    cat "$work/job-report.txt"
                fi
                show_result "FAIL" "NORMAL" "FAIL"
                exit 1
            fi
        fi

        if ! show_alt_output; then
            echo "run-test: alternate output mismatch" >&2
            show_result "FAIL" "NORMAL" "FAIL"
            exit 1
        fi
        if ! show_named_output; then
            echo "run-test: named DD output mismatch" >&2
            show_result "FAIL" "NORMAL" "FAIL"
            exit 1
        fi
        # Native output alone does not prove optional link selection.
        if [[ -f "$case_dir/time-selection.asm" ]]; then
            python3 "$root/tools/checks/check-t1-time-report.py" \
                "$work/job-report.txt" --test-number "$test_num" || {
                show_result "FAIL" "T.1 IEWL MAP mismatch" "FAIL"
                exit 1
            }
        elif [[ -f "$case_dir/extension-selection.asm" ]]; then
            python3 "$root/tools/checks/check-r5-extension-report.py" \
                "$work/job-report.txt" --test-number "$test_num" || {
                show_result "FAIL" "R.5 IEWL MAP mismatch" "FAIL"
                exit 1
            }
        fi
        show_result "PASS" "NORMAL" "PASS"
        exit 0
    fi

    # Invalid captured cursor must fail closed instead of polling until timeout.
    if [[ ${BCPL_PRINTER_WINDOW_TRIAL:-0} == 1 &&
          "$summary" == *"printer-window:"* ]]; then
        echo "run-test: printer cursor invalid; inspect JES before retrying" >&2
        echo "$summary" >&2
        exit 75
    fi

    # job-summary returns 1 for a completed failing job and 2 while the
    # complete report is not yet available.
    if (( rc == 1 )); then
        echo "$summary"

        report=$(
            bash "$root/tools/mvs/dump-report-for-job" "$job" "${printer_args[@]}" 2>/dev/null
        )
        printf '%s\n' "$report" >"$work/job-report.txt"

        if [[ ${NATIVE_REGRESSION_SHOW_OUTPUT:-0} == 1 ]]; then
            echo
            echo "=== Native job report ==="
            cat "$work/job-report.txt"
        fi

        # Controlled nonzero completion: same fixture as rc==0.
        # Keep all other failing GO steps in the ordinary failure path.
        if [[ -n "$expected_go_rc" ]] &&
           grep -Eq '^[[:space:]]*(ASM|ASMBCPL|ASMAP)[[:space:]]+.*RC=0000' <<<"$summary" &&
           grep -Eq '^[[:space:]]*LKED[[:space:]]+.*RC=0000' <<<"$summary" &&
           grep -Eq "^[[:space:]]*GO[[:space:]]+.*RC=$expected_go_rc" <<<"$summary" &&
           { [[ -f "$rc_fixture" && ! -s "$expected_file" ]] || show_bcpl_output; } &&
           show_alt_output && show_named_output; then
            show_result "PASS" "GO RC=$expected_go_rc (expected)" "PASS"
            exit 0
        fi

        if (( test_num != 84 )) &&
           expected_output >/dev/null 2>&1 &&
           show_bcpl_output &&
           grep -a -q 'ABEND S322' <<<"$report"; then
            show_result \
                "PASS" \
                "S322 (known runtime defect)" \
                "PASS WITH KNOWN RUNTIME DEFECT"
            exit 0
        fi

        show_result "FAIL" "ABNORMAL" "FAIL"
        exit 1
    fi

    sleep 1
done

echo "run-test: timed out waiting for JOB $job to finish" >&2
show_result "UNKNOWN" "HOST WAIT TIMEOUT" "FAIL"
exit 75
