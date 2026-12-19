"""Run: python evaluate.py starter   (or: python evaluate.py solution)"""
import importlib.util
import os
import sys
import unittest

which = sys.argv[1] if len(sys.argv) > 1 else "starter"
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("exercise", os.path.join(here, which, "exercise.py"))
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)
START = dict(rpm=4_000, itpm=2_000_000, otpm=400_000)   # Haiku 5.5 Start tier, 22 Nov 2026


def body(code=None):
    err = {"type": "rate_limit_error", "message": "x"}
    if code:
        err["details"] = {"error_code": code}
    return {"type": "error", "error": err}


class Tests(unittest.TestCase):
    def test_itpm_binds_for_big_prompts(self):
        self.assertEqual(ex.binding_limit(**START, avg_input=3_000, avg_output=400), (666, "ITPM"))

    def test_otpm_binds_for_long_answers(self):
        self.assertEqual(ex.binding_limit(**START, avg_input=500, avg_output=2_000), (200, "OTPM"))

    def test_rpm_binds_for_tiny_calls(self):
        self.assertEqual(ex.binding_limit(**START, avg_input=100, avg_output=10), (4_000, "RPM"))

    def test_cache_hits_do_not_count(self):
        self.assertEqual(ex.binding_limit(**START, avg_input=3_000, avg_output=100, cache_hit=0.8), (3_333, "ITPM"))

    def test_kinds(self):
        self.assertEqual(ex.kind_of_429(body("enforced_spend_limit_reached")), "spend_cap")
        self.assertEqual(ex.kind_of_429(body("ramp_limit_exceeded")), "ramp")
        self.assertEqual(ex.kind_of_429(body()), "rate")

    def test_never_retry_spend_cap(self):
        self.assertIsNone(ex.wait_seconds("spend_cap", None, 1))

    def test_retry_after_wins(self):
        self.assertEqual(ex.wait_seconds("rate", 7, 3), 7.0)

    def test_backoff_without_header(self):
        self.assertEqual([ex.wait_seconds("ramp", None, a) for a in (1, 2, 3, 9)], [1.0, 2.0, 4.0, 30.0])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=1)
