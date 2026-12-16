"""Host-only selection and invocation planning. No runner imports or execution."""
from dataclasses import dataclass

from registry import require


@dataclass(frozen=True)
class Invocation:
    adapter: str
    unit: str
    requested: tuple
    outcomes: tuple


@dataclass(frozen=True)
class Campaign:
    selectors: tuple
    requested: tuple
    invocations: tuple
    historical: bool


def campaign(reg, selectors, ids, historical=False):
    """Preserve adapter order inside a shared unit and request order across units."""
    chosen = set(ids)
    calls = {}
    for identity in ids:
        unit = reg.tests[identity]["unit"]
        adapter = reg.execution(identity)["adapter"]
        if historical:
            # The two historical probe panels use their own driver and stop rules.
            adapter = selectors[0]
        key = adapter, unit
        if key in calls:
            continue
        members = (identity,)
        if unit in reg.units:
            require(reg.units[unit]["adapter"] == adapter, f"{unit}: wrong adapter")
            members = tuple(i for i in reg.select(adapter) if reg.tests[i]["unit"] == unit)
            require(set(members) == {i for i, t in reg.tests.items() if t["unit"] == unit},
                    f"{unit}: incomplete adapter membership")
        calls[key] = Invocation(adapter, unit, tuple(i for i in members if i in chosen), members)
    return Campaign(tuple(selectors), tuple(ids), tuple(calls.values()), historical)


def plan(reg, *, suites=(), tests=(), families=()):
    """Empty selection describes the historical listing. Execution needs explicit input."""
    require(sum(bool(group) for group in (suites, tests, families)) <= 1,
            "cannot mix suite, test and family selectors")
    selectors = suites or tests or families
    require(len(set(selectors)) == len(selectors), "duplicate selector")
    if tests:
        ids = []
        for token in tests:
            require(token in reg.tests or token in reg.aliases, f"unknown test {token}")
            identity = token if token in reg.tests else reg.resolve(token)
            require(identity in reg.tests, f"retired test {identity}")
            ids.append(identity)
        require(len(set(ids)) == len(ids), "duplicate test identity")
    elif families:
        known = {s["family"] for s in reg.suites.values()}
        require(set(families) <= known, "unknown family")
        ids = [i for s in reg.suites.values() if s["family"] in families
               for i in reg.select(s["suite_no"])]
    else:
        if not suites or all(s in reg.suites for s in suites):
            return tuple(campaign(reg, (s,), reg.select(s), historical=True)
                         for s in reg.suites if not suites or s in suites)
        require(all(s in reg.owned for s in suites),
                "unknown suite or mixed historical and owner scopes")
        ids = [i for no in reg.owned if no in suites for i in reg.select(no)]
    return (campaign(reg, selectors, ids),)


def batches(reg, campaigns):
    """Group units by adapter in registry order, keeping historical contexts distinct."""
    groups = {}
    for campaign in campaigns:
        for call in campaign.invocations:
            group = groups.setdefault(call.adapter, {})
            for identity in call.outcomes:
                require(identity not in group, f"{identity}: duplicate dispatch")
                group[identity] = identity in call.requested
    result = {}
    for adapter in reg.suites:
        if adapter not in groups:
            continue
        group = groups[adapter]
        ordered = {i: group[i] for i in reg.select(adapter) if i in group}
        require(ordered.keys() == group.keys(), f"{adapter}: incompatible selection")
        result[adapter] = ordered
    require(result and result.keys() == groups.keys(), "missing or unknown adapter")
    return result
