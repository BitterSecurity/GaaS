"""Deterministic, offline community-energy planning and simulation."""

import hashlib
import json

VERSION = 1
CONSENT = "I consent to simulate this plan"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def fields(value, expected, name):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError(f"{name} must contain exactly: {', '.join(expected)}")


def text(value, name):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{name} must be a non-empty, trimmed string")
    return value


def integer(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def make_plan(scenario):
    fields(scenario, ("version", "community", "supply_kwh", "consumers", "policy"), "scenario")
    if type(scenario["version"]) is not int or scenario["version"] != VERSION:
        raise ValueError("unsupported scenario version")
    text(scenario["community"], "community")
    supply = integer(scenario["supply_kwh"], "supply_kwh")
    policy = scenario["policy"]
    fields(policy, ("allow_simulation", "max_allocation_kwh"), "policy")
    if type(policy["allow_simulation"]) is not bool:
        raise ValueError("allow_simulation must be a boolean")
    cap = integer(policy["max_allocation_kwh"], "max_allocation_kwh")
    consumers = scenario["consumers"]
    if not isinstance(consumers, list) or not consumers:
        raise ValueError("consumers must be a non-empty list")
    seen = set()
    for consumer in consumers:
        fields(consumer, ("id", "demand_kwh", "priority"), "consumer")
        name = text(consumer["id"], "consumer id")
        if name in seen:
            raise ValueError("consumer ids must be unique")
        seen.add(name)
        integer(consumer["demand_kwh"], "demand_kwh")
        integer(consumer["priority"], "priority")
    remaining = min(supply, cap)
    actions = []
    for consumer in sorted(consumers, key=lambda c: (c["priority"], c["id"])):
        allocated = min(remaining, consumer["demand_kwh"])
        remaining -= allocated
        actions.append({"consumer_id": consumer["id"], "allocated_kwh": allocated})
    return {"version": VERSION, "scenario": scenario, "actions": actions}


def validate_plan(plan):
    fields(plan, ("version", "scenario", "actions"), "plan")
    if type(plan["version"]) is not int or plan["version"] != VERSION:
        raise ValueError("unsupported plan version")
    # Compare canonical JSON as Python equality treats booleans and integers as equal.
    if canonical(plan) != canonical(make_plan(plan["scenario"])):
        raise ValueError("plan does not match its scenario")
    if not plan["scenario"]["policy"]["allow_simulation"]:
        raise ValueError("policy does not permit simulation")


def approve(plan, approver, consent):
    validate_plan(plan)
    text(approver, "approver")
    if consent != CONSENT:
        raise ValueError(f"consent must be exactly: {CONSENT}")
    return {"version": VERSION, "plan_sha256": digest(plan), "approver": approver, "consent": consent}


def simulate(plan, approval):
    validate_plan(plan)
    fields(approval, ("version", "plan_sha256", "approver", "consent"), "approval")
    expected = approve(plan, approval["approver"], approval["consent"])
    if canonical(approval) != canonical(expected):
        raise ValueError("approval does not match this plan")
    scenario = plan["scenario"]
    consumers = {c["id"]: c for c in scenario["consumers"]}
    results = []
    for action in plan["actions"]:
        demand = consumers[action["consumer_id"]]["demand_kwh"]
        results.append({"consumer_id": action["consumer_id"], "demand_kwh": demand,
                        "allocated_kwh": action["allocated_kwh"],
                        "unmet_kwh": demand - action["allocated_kwh"]})
    allocated = sum(item["allocated_kwh"] for item in results)
    return {"version": VERSION, "plan": plan, "approval": approval, "results": results,
            "totals": {"supply_kwh": scenario["supply_kwh"],
                       "demand_kwh": sum(item["demand_kwh"] for item in results),
                       "allocated_kwh": allocated,
                       "unmet_kwh": sum(item["unmet_kwh"] for item in results),
                       "unused_supply_kwh": scenario["supply_kwh"] - allocated}}


def replay(evidence):
    fields(evidence, ("version", "plan", "approval", "results", "totals"), "evidence")
    if canonical(evidence) != canonical(simulate(evidence["plan"], evidence["approval"])):
        raise ValueError("evidence does not match replay")
    return {"version": VERSION, "verified": True, "evidence_sha256": digest(evidence)}
