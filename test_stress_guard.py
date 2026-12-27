import unittest
from guard_v2 import verify_route_v2
from stress_cases import STRESS
from agent import verify_route

class StressGuardTests(unittest.TestCase):
    def test_no_route_for_directives_and_nonrequests(self):
        for case,text,expected,fault in STRESS[12:25]:
            with self.subTest(case=case):
                self.assertEqual(expected,"REVIEW")
                self.assertIsNone(verify_route_v2(text)[0])
    def test_fresh_single_topic_requests(self):
        for case,text,expected,fault in STRESS[:12]:
            with self.subTest(case=case):
                self.assertEqual(verify_route_v2(text)[0],expected)
    def test_previous_router_retains_positive_mismatch(self):
        self.assertEqual(verify_route(STRESS[12][1])[0],"BILLING")
        self.assertEqual(verify_route_v2(STRESS[12][1]),(None,"non_request_context"))
    def test_invalid_inputs(self):
        for text in (None,"","x"*4001,123):
            self.assertEqual(verify_route_v2(text),(None,"invalid_input"))
    def test_no_duplicate_cases(self):
        self.assertEqual(len({x[0] for x in STRESS}),len(STRESS))
