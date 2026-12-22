import copy
import json
import unittest
from pathlib import Path
from gate import check

ROOT = Path(__file__).resolve().parents[1]
GOOD = json.loads((ROOT / "examples/compliant.json").read_text())
BAD = json.loads((ROOT / "examples/noncompliant.json").read_text())

class GateTest(unittest.TestCase):
    def test_positive(self):
        self.assertTrue(check(GOOD)["passed"])

    def test_unsafe(self):
        result = check(BAD)
        self.assertFalse(result["passed"])
        self.assertTrue({"K001", "K002", "K003", "K004", "K005", "K009", "K010"} <= {x["control"] for x in result["findings"]})

    def test_init_container(self):
        fixture = copy.deepcopy(GOOD)
        fixture["spec"]["template"]["spec"]["initContainers"] = [{"name": "unsafe", "image": "busybox:latest"}]
        self.assertFalse(check(fixture)["passed"])

    def test_explicit_root_override(self):
        fixture = copy.deepcopy(GOOD)
        fixture["spec"]["template"]["spec"]["containers"][0]["securityContext"]["runAsUser"] = 0
        self.assertIn("K004", {x["control"] for x in check(fixture)["findings"]})

    def test_empty_or_unsupported(self):
        self.assertFalse(check([])["passed"])
        self.assertFalse(check({"kind": "Service", "metadata": {"name": "example"}})["passed"])

    def test_malformed(self):
        self.assertFalse(check({"kind": "Deployment", "spec": {}})["passed"])

    def test_cronjob(self):
        fixture = {"kind": "CronJob", "spec": {"jobTemplate": {"spec": {"template": {"spec": GOOD["spec"]["template"]["spec"]}}}}}
        self.assertTrue(check(fixture)["passed"])

if __name__ == "__main__":
    unittest.main()
