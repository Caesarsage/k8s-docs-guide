"""Detections read facts and give a hint; config overrides win over discovery. No network."""

import unittest

from gen import config, discover, render

CTX = {"release": "1.38", "prev": "1.37", "next": "1.39", "cut_utc": "16:00"}


def pr(number, state="open", labels=(), base="main"):
    return {"number": number, "url": f"https://example.test/{number}", "state": state, "base": base,
            "labels": list(labels), "merge_sha": "abcdef1234567890" if state == "merged" else None}


def sunset(states):
    by = {f"v1.{37 - i}": pr(100 + i, s) for i, s in enumerate(states)}
    return {"by_version": by, "list": ", ".join(f"#{p['number']}" for p in by.values())}


class Detections(unittest.TestCase):
    def test_unknown_detection_is_pending(self):
        self.assertEqual(discover.detect("no-such", {}, CTX), ("pending", ""))

    def test_freeze(self):
        self.assertEqual(discover.detect("freeze", {}, CTX)[0], "pending")
        issue = {"number": 7, "url": "u", "state": "open", "blocking": True}
        status, evidence = discover.detect("freeze", {"freeze_issue": issue}, CTX)
        self.assertEqual(status, "done")
        self.assertIn("tide/merge-blocker", evidence)
        self.assertEqual(discover.detect("unfreeze", {"freeze_issue": issue}, CTX)[0], "pending")
        self.assertEqual(discover.detect("unfreeze", {"freeze_issue": dict(issue, state="closed")}, CTX)[0], "done")

    def test_sunset_prs_count_all_four(self):
        three = {"sunset_prs": sunset(["merged", "merged", "merged", "open"])}
        self.assertEqual(discover.detect("sunset_open", three, CTX)[0], "done")
        status, evidence = discover.detect("sunset_merged", three, CTX)
        self.assertEqual(status, "partial")
        self.assertTrue(evidence.startswith("3/4 merged"))
        self.assertEqual(discover.detect("sunset_merged", {"sunset_prs": sunset(["merged"] * 4)}, CTX)[0], "done")

    def test_reviews_wait_for_both_labels(self):
        facts = {"integration_pr": pr(1, labels=["lgtm", "approved"]), "schedule_pr": pr(2, labels=["lgtm"])}
        status, evidence = discover.detect("reviews", facts, CTX)
        self.assertEqual(status, "partial")
        self.assertIn("1/2 ready", evidence)
        self.assertIn("#2", evidence)

    def test_merged_pr_shows_its_short_hash(self):
        status, evidence = discover.detect("integration_merged", {"integration_pr": pr(1, "merged")}, CTX)
        self.assertEqual(status, "done")
        self.assertIn("`abcdef12`", evidence)

    def test_retarget_checks_the_base_branch(self):
        facts = {"sunset_prs": sunset(["open"] * 4)}
        self.assertEqual(discover.detect("retarget", facts, CTX)[0], "pending")
        facts["sunset_prs"]["by_version"]["v1.37"]["base"] = "release-1.37"
        self.assertEqual(discover.detect("retarget", facts, CTX)[0], "done")


class Overrides(unittest.TestCase):
    def test_config_fact_wins(self):
        self.assertEqual(discover.merge({"release_tag": False}, {"release_tag": True}), {"release_tag": True})

    def test_pr_number_override_keeps_discovered_details(self):
        found = {"final_notes_pr": pr(3157, "merged")}
        self.assertEqual(discover.merge(found, {"final_notes_pr": 3157}), found)


class PlanWithFacts(unittest.TestCase):
    def test_detections_show_but_never_tick(self):
        catalog = config.load_catalog()
        cfg = config.load_release(config.ROOT / "releases" / "v1.38")
        tasks = config.bind_tasks(catalog, cfg)
        facts = {"integration_pr": pr(57502, "merged"), "release_tag": True}
        md, _ = render.plan_markdown(cfg, catalog, tasks, facts)
        self.assertIn("## Key facts", md)
        self.assertIn("✅ [#57502]", md)
        self.assertNotIn("checked", md)
        body = render.issue_body(cfg, tasks, facts)
        self.assertIn("✅", body)
        self.assertFalse(any(render.ticks(body).values()))


if __name__ == "__main__":
    unittest.main()
