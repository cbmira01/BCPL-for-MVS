"""Read regression identities without importing an execution adapter."""
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "tests/registry"


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Loader(yaml.SafeLoader):
    """Reject repeated keys before PyYAML silently keeps the last value."""

    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            name = self.construct_object(key)
            require(isinstance(name, str) and name not in seen,
                    f"{key.start_mark}: duplicate or non-string key {name!r}")
            seen.add(name)
        return super().construct_mapping(node, deep)


def read(path):
    with path.open(encoding="utf8") as stream:
        return yaml.load(stream, Loader=Loader)


def fields(record, required, where, optional=""):
    required = set(required.split())
    require(isinstance(record, dict) and required <= record.keys()
            and record.keys() <= required.union(optional.split()), f"{where}: invalid fields")


def strings(items, where):
    require(isinstance(items, list) and items and all(isinstance(x, str) and x.strip()
            for x in items) and len(set(items)) == len(items), f"{where}: invalid list")


def path(value):
    require(isinstance(value, str) and value and not Path(value).is_absolute()
            and ".." not in Path(value).parts, f"unsafe path {value!r}")
    p = ROOT / value
    require(p.exists() and p.resolve().is_relative_to(ROOT), f"missing or external: {value}")
    return p


def number(value, width):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]{%d}" % width, value)
            and int(value), f"invalid {width}-digit number {value!r}")
    return value


class Registry:
    def __init__(self, directory=DIRECTORY):
        index = read(directory / "suites.yaml")
        fields(index, "suites selections units gates", "index")
        self.suites, self.owned, self.tests, self.aliases = {}, {}, {}, {}
        self.units, self.gates = index["units"], index["gates"]
        for suite in index["suites"]:
            fields(suite, "suite_no suite_name family tests runner engine profiles", "suite")
            no = number(suite["suite_no"], 3)
            name = suite["suite_name"]
            require(re.fullmatch("[a-z][a-z0-9-]*", name) and name not in self.suites
                    and no not in self.owned, f"duplicate or invalid suite {no} {name}")
            require(suite["tests"] == f"{no}-{name}.yaml", f"{name}: registry filename")
            require(path(suite["runner"]).is_file(), f"{name}: invalid runner")
            strings(suite["profiles"], name)
            self.suites[name], self.owned[no] = suite, []
            doc = read(directory / suite["tests"])
            fields(doc, "tests", name)
            names = set()
            for row in doc["tests"]:
                self.add_test(no, row, names)
            require(self.owned[no], f"{name}: empty suite")
        require({p.name for p in directory.glob("*.yaml")} ==
                {"suites.yaml", *(s["tests"] for s in self.suites.values())}, "unindexed YAML")
        self.selections = index["selections"]
        require(self.selections.keys() == self.suites.keys(), "missing or unknown selector")
        for name, selection in self.selections.items():
            if selection == "owned":
                self.selections[name] = self.owned[self.suites[name]["suite_no"]]
            else:
                strings(selection, name)
                require(set(selection) <= self.tests.keys(), f"{name}: unknown test")
        self.check_units()

    def add_test(self, no, row, names):
        fields(row, "test_no test_name legacy_id unit fixture requires policy", no, "aliases reason")
        identity = no + "-" + number(row["test_no"], 4)
        label = row["test_name"]
        require(identity not in self.tests and label not in names and
                re.fullmatch("[a-z0-9][a-z0-9/-]*", label), f"{identity}: name or number")
        names.add(label)
        strings(row["requires"], identity)
        fixtures = row["fixture"]
        if isinstance(fixtures, str):
            fixtures = [fixtures]
        strings(fixtures, identity)
        for fixture in fixtures:
            path(fixture)
        policy = row["policy"]
        require(policy in ("standard", "skip-installed", "device-opt-in", "diagnostic")
                and (policy == "standard" or isinstance(row.get("reason"), str)
                     and row["reason"].strip()), f"{identity}: policy or reason")
        if "aliases" in row:
            strings(row["aliases"], identity)
        for alias in [row["legacy_id"], *row.get("aliases", [])]:
            require(isinstance(alias, str) and alias.strip() == alias and alias
                    and alias not in self.aliases and not re.fullmatch(r"\d{3}-\d{4}", alias),
                    f"{identity}: duplicate or invalid alias {alias!r}")
            self.aliases[alias] = identity
        self.tests[identity] = row
        self.owned[no].append(identity)

    def check_units(self):
        shared = {t["unit"] for t in self.tests.values() if t["unit"] != t["legacy_id"]}
        require(self.units.keys() == shared, "missing or unused shared unit")
        for unit, config in self.units.items():
            fields(config, "adapter runner engine profiles requires", unit)
            adapter = self.suites[config["adapter"]]
            require(all(config[k] == adapter[k] for k in ("runner", "engine", "profiles")),
                    f"{unit}: inconsistent adapter")
        for identity, row in self.tests.items():
            if row["unit"] in self.units:
                require(row["requires"] == self.units[row["unit"]]["requires"],
                        f"{identity}: inconsistent shared prerequisites")

    def select(self, selector):
        return tuple((self.owned if selector.isdecimal() else self.selections)[selector])

    def resolve(self, alias, selector=None):
        identity = self.aliases[alias]
        if selector is not None:
            require(identity in self.select(selector), f"{alias} outside {selector}")
        return identity

    def execution(self, identity):
        """Resolve the owning adapter, including a cross-suite shared unit."""
        row = self.tests[identity]
        if row["unit"] in self.units:
            return dict(self.units[row["unit"]])
        suite = next(s for s in self.suites.values() if s["suite_no"] == identity[:3])
        return dict(adapter=suite["suite_name"], runner=suite["runner"], engine=suite["engine"],
                    profiles=suite["profiles"], requires=row["requires"])

    def display(self, identity):
        t = self.tests[identity]
        return f"{identity} {t['test_name']} ({t['legacy_id']})"
