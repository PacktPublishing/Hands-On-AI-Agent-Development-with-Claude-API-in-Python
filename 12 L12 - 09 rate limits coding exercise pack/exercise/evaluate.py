import unittest

from exercise import binding_limit, kind_of_429, wait_seconds

# Claude Haiku 5.5, Start tier, platform.claude.com/docs/en/api/rate-limits (22 Nov 2026)
START = dict(rpm=4_000, itpm=2_000_000, otpm=400_000)


def body(code=None):
    err = {"type": "rate_limit_error", "message": "Rate limited"}
    if code:
        err["details"] = {"error_code": code}
    return {"type": "error", "error": err}


class Evaluate(unittest.TestCase):
    def test_1_itpm_binds_for_big_prompts(self):
        # 2,000,000 / 3,000 = 666 ; 400,000 / 400 = 1,000 ; RPM 4,000
        self.assertEqual(binding_limit(**START, avg_input=3_000, avg_output=400), (666, "ITPM"),
                         "Take the smallest of RPM, ITPM / input tokens and OTPM / output tokens (round down).")

    def test_2_otpm_binds_for_long_answers(self):
        # 2,000,000 / 500 = 4,000 ; 400,000 / 2,000 = 200
        self.assertEqual(binding_limit(**START, avg_input=500, avg_output=2_000), (200, "OTPM"),
                         "Long answers: output tokens per minute is the wall.")

    def test_3_rpm_binds_for_tiny_calls(self):
        self.assertEqual(binding_limit(**START, avg_input=100, avg_output=10), (4_000, "RPM"),
                         "Tiny calls: requests per minute is the wall.")

    def test_4_cache_reads_do_not_count_toward_itpm(self):
        # 80% cache hit: only 600 of 3,000 input tokens count -> 2,000,000 / 600 = 3,333
        self.assertEqual(binding_limit(**START, avg_input=3_000, avg_output=100, cache_hit=0.8), (3_333, "ITPM"),
                         "Cached input tokens (cache_read_input_tokens) don't count toward ITPM.")

    def test_5_kind_of_429(self):
        self.assertEqual(kind_of_429(body("enforced_spend_limit_reached")), "spend_cap")
        self.assertEqual(kind_of_429(body("ramp_limit_exceeded")), "ramp")
        self.assertEqual(kind_of_429(body()), "rate", "No details / error_code means an ordinary rate limit.")

    def test_6_never_retry_spend_cap(self):
        self.assertIsNone(wait_seconds("spend_cap", None, 1),
                          "The spend-cap 429 fails until the cap resets: return None (don't retry).")
        self.assertIsNone(wait_seconds("spend_cap", None, 5))

    def test_7_retry_after_wins(self):
        self.assertEqual(wait_seconds("rate", 7, 3), 7.0, "When retry-after is present, wait exactly that long.")
        self.assertEqual(wait_seconds("ramp", 2, 1), 2.0)

    def test_8_backoff_without_header(self):
        self.assertEqual([wait_seconds("ramp", None, a) for a in (1, 2, 3, 9)], [1.0, 2.0, 4.0, 30.0],
                         "No retry-after: back off 1, 2, 4 ... seconds, capped at 30.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
