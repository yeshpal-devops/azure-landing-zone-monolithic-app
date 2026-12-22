import unittest
from datetime import datetime,timedelta,timezone
from slo import evaluate
def records(errors):
    start=datetime(2026,12,22,tzinfo=timezone.utc)
    return [{"timestamp":(start+timedelta(minutes=i)).isoformat(),"requests":100,"errors":errors} for i in range(60)]
class SloTest(unittest.TestCase):
    def test_burn(self):self.assertEqual(evaluate(records(5))["status"],"alert")
    def test_healthy(self):self.assertEqual(evaluate(records(0))["status"],"ok")
    def test_incomplete(self):self.assertEqual(evaluate(records(5)[:-1])["status"],"unknown")
    def test_zero(self):
        r=records(0)
        for x in r:x["requests"]=0
        self.assertEqual(evaluate(r)["status"],"unknown")
    def test_invalid(self):
        r=records(0);r[0]["errors"]=101
        with self.assertRaises(ValueError):evaluate(r)
if __name__=="__main__":unittest.main()
