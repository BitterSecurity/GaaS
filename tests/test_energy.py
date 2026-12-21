import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from gaas import CONSENT, approve, make_plan, replay, simulate

ROOT = Path(__file__).resolve().parents[1]


def scenario():
    return {"version": 1, "community": "Town", "supply_kwh": 10,
            "consumers": [{"id": "b", "demand_kwh": 8, "priority": 1},
                          {"id": "a", "demand_kwh": 7, "priority": 1}],
            "policy": {"allow_simulation": True, "max_allocation_kwh": 9}}


class EnergyTests(unittest.TestCase):
    def test_priority_tiebreak_and_cap(self):
        plan = make_plan(scenario())
        self.assertEqual(plan["actions"], [{"consumer_id": "a", "allocated_kwh": 7},
                                           {"consumer_id": "b", "allocated_kwh": 2}])
        result = simulate(plan, approve(plan, "Alice", CONSENT))
        self.assertEqual(result["totals"], {"supply_kwh": 10, "demand_kwh": 15,
                          "allocated_kwh": 9, "unmet_kwh": 6, "unused_supply_kwh": 1})
        self.assertTrue(replay(result)["verified"])

    def test_zero_and_surplus(self):
        s = scenario()
        s["supply_kwh"] = 0
        self.assertEqual([a["allocated_kwh"] for a in make_plan(s)["actions"]], [0, 0])
        s["supply_kwh"] = 100
        s["policy"]["max_allocation_kwh"] = 100
        plan = make_plan(s)
        self.assertEqual(simulate(plan, approve(plan, "Alice", CONSENT))["totals"]["unused_supply_kwh"], 85)

    def test_policy_consent_and_plan_binding(self):
        s = scenario()
        plan = make_plan(s)
        with self.assertRaises(ValueError):
            approve(plan, "Alice", "yes")
        approval = approve(plan, "Alice", CONSENT)
        altered = copy.deepcopy(s)
        altered["supply_kwh"] = 11
        with self.assertRaises(ValueError):
            simulate(make_plan(altered), approval)
        s["policy"]["allow_simulation"] = False
        with self.assertRaises(ValueError):
            simulate(make_plan(s), approval)
        with self.assertRaises(ValueError):
            approve(make_plan(s), "Alice", CONSENT)

    def test_tampering_and_invalid_inputs(self):
        plan = make_plan(scenario())
        approval = approve(plan, "Alice", CONSENT)
        evidence = simulate(plan, approval)
        evidence["totals"]["allocated_kwh"] += 1
        with self.assertRaises(ValueError):
            replay(evidence)
        plan["actions"][0]["allocated_kwh"] = True
        with self.assertRaises(ValueError):
            simulate(plan, approval)
        for invalid in (-1, True, 1.5):
            s = scenario()
            s["supply_kwh"] = invalid
            with self.assertRaises(ValueError):
                make_plan(s)
        s = scenario()
        s["consumers"][1]["id"] = "b"
        with self.assertRaises(ValueError):
            make_plan(s)

    def test_cli_end_to_end_and_replay_failure(self):
        def run(*args):
            return subprocess.run([sys.executable, "-m", "gaas", *map(str, args)],
                                  cwd=ROOT, text=True, capture_output=True)

        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            plan_file, approval_file, evidence_file = (directory / name for name in ("plan", "approval", "evidence"))
            planned = run("plan", ROOT / "examples/community.json")
            self.assertEqual(planned.returncode, 0, planned.stderr)
            plan_file.write_text(planned.stdout)
            approved = run("approve", plan_file, "--by", "Alice", "--consent", CONSENT)
            self.assertEqual(approved.returncode, 0, approved.stderr)
            approval_file.write_text(approved.stdout)
            simulated = run("simulate", plan_file, approval_file)
            self.assertEqual(simulated.returncode, 0, simulated.stderr)
            self.assertEqual(json.loads(simulated.stdout)["totals"]["allocated_kwh"], 90)
            evidence_file.write_text(simulated.stdout)
            verified = run("replay", evidence_file)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            self.assertTrue(json.loads(verified.stdout)["verified"])
            evidence = json.loads(simulated.stdout)
            evidence["results"][0]["unmet_kwh"] = 99
            evidence_file.write_text(json.dumps(evidence))
            self.assertNotEqual(run("replay", evidence_file).returncode, 0)
            plan_file.write_text('{"version": 1, "version": 1}')
            self.assertNotEqual(run("approve", plan_file, "--by", "Alice", "--consent", CONSENT).returncode, 0)


if __name__ == "__main__":
    unittest.main()
