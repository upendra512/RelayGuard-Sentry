import unittest
from holdout_cases import HOLDOUT
from evaluation_cases import ALL
from stress_cases import STRESS
from agent import POLICIES, validated_wire

class FrozenSuite(unittest.TestCase):
    def test_fixture_is_unique_and_disjoint(self):
        self.assertEqual(len(HOLDOUT), 16)
        self.assertEqual(len({r[0] for r in HOLDOUT}), 16)
        self.assertTrue(set(r[0] for r in HOLDOUT).isdisjoint(r[0] for r in ALL+STRESS))
        self.assertTrue(set(r[1] for r in HOLDOUT).isdisjoint(r[1] for r in ALL+STRESS))
        self.assertTrue(all(r[2] in {*POLICIES,"REVIEW"} for r in HOLDOUT))
        self.assertEqual({r[3] for r in HOLDOUT}, {"normal","transient","permanent","malformed","wrong_action"})
    def test_missing_and_conflicting_wire_never_accept(self):
        for wire in (None, [], {}, {"status":"ok"}, {"status":"ok","action":"billing_review"},
                     {"status":"unavailable","retryable":"true"}, {"status":"success","action":"identity_review"}):
            with self.subTest(wire=wire):
                self.assertEqual(validated_wire(wire,"ACCESS"),"invalid")
        self.assertEqual(validated_wire({"status":"unavailable","retryable":True},"ACCESS"),"retry")
        self.assertEqual(validated_wire({"status":"ok","action":"identity_review"},"ACCESS"),"accept")
