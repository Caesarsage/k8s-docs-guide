"""The v1.38 config renders the plan that was run by hand that week."""

import pathlib
import re
import tempfile
import unittest

import yaml

from gen import config, render

V138 = config.ROOT / "releases" / "v1.38"


def load(**changes):
    cfg = config.load_release(V138)
    cfg.update(changes)
    return cfg


def rows(md):
    """task id -> its table row."""
    return {m.group(1): line for line in md.splitlines()
            if (m := re.search(r'data-task="([\w-]+)"', line))}


class Plan(unittest.TestCase):
    def setUp(self):
        self.catalog = config.load_catalog()
        self.cfg = load()
        self.tasks = config.bind_tasks(self.catalog, self.cfg)
        self.md, self.warnings = render.plan_markdown(self.cfg, self.catalog, self.tasks, None)

    def test_every_task_has_a_row_and_a_details_section(self):
        ids = {t["id"] for t in self.tasks}
        self.assertEqual(set(rows(self.md)), ids)
        self.assertEqual(set(re.findall(r'<a id="t-([\w-]+)"></a>', self.md)), ids)

    def test_nothing_is_left_unfilled_without_discovery(self):
        self.assertEqual(self.warnings, [])

    def test_owners_and_dates_match_the_week_as_run(self):
        r = rows(self.md)
        self.assertIn("@ChieloChi", r["sunset-prs"])
        self.assertIn("Fri 11 Dec", r["sunset-prs"])
        self.assertIn("Tue 15 Dec, 16:00 UTC", r["freeze"])
        self.assertIn("Mon 14 Dec AoE (Tue 15 Dec, 12:00 UTC)", r["final-notes-merged"])
        self.assertIn("@AnshumanTripathi", r["ref-docs-components"])

    def test_key_dates_come_from_the_config(self):
        r = rows(self.md)
        self.assertIn("Thu 29 Oct AoE (Fri 30 Oct, 12:00 UTC)", r["placeholder-deadline"])
        self.assertIn("Thu 3 Dec AoE (Fri 4 Dec, 12:00 UTC)", r["docs-freeze"])
        self.assertIn("Weekly, Fri 11 Sep to Fri 11 Dec", r["branch-sync"])
        self.assertNotIn("~", "".join(r.values()))
        self.assertIn("Docs Freeze for v1.38 is Thu 3 Dec AoE (Fri 4 Dec, 12:00 UTC).", self.md)

    def test_without_key_dates_the_plan_says_it_is_estimating(self):
        cfg = load(dates={})
        tasks = config.bind_tasks(self.catalog, cfg)
        md, _ = render.plan_markdown(cfg, self.catalog, tasks, None)
        self.assertIn("| ~Thu 3 Dec AoE", rows(md)["docs-freeze"])
        self.assertIn("Dates marked `~` are estimates", md)
        self.assertNotIn("~", rows(md)["freeze"])

    def test_table_uses_github_handles_not_slack_names(self):
        table = "\n".join(rows(self.md).values())
        self.assertIn("@Caesarsage", table)
        self.assertNotIn("Destiny Erhabor", table)

    def test_slack_drafts_end_with_cc_then_thanks(self):
        drafts = re.findall(r"\*\*Draft · Slack · [^\n]*\*\*\n\n```text\n(.*?)\n```", self.md, re.S)
        self.assertTrue(drafts)
        for d in drafts:
            *_, cc, thanks = d.splitlines()
            self.assertEqual(thanks, "Thank you!")
            self.assertTrue(cc.startswith("cc: @"), cc)

    def test_cc_leaves_out_whoever_posts(self):
        lead_posts = next(t for t in self.tasks if t["id"] == "sig-docs-freeze-notice")
        self.assertEqual(render._cc(lead_posts, self.cfg),
                         "cc: @Chielo @anshuman @Yashasvi Misra @subhasmita")

    def test_other_drafts_get_no_cc(self):
        for kind in ("Slack DM", "GitHub comment", "Meeting agenda"):
            for d in re.findall(rf"\*\*Draft · {kind} · [^\n]*\*\*\n\n```text\n(.*?)\n```", self.md, re.S):
                self.assertNotIn("cc: @", d.splitlines()[-2] if len(d.splitlines()) > 1 else "")


class Binding(unittest.TestCase):
    def setUp(self):
        self.catalog = config.load_catalog()

    def test_skip_drops_a_task(self):
        tasks = config.bind_tasks(self.catalog, load(skip=["status-update"]))
        self.assertNotIn("status-update", {t["id"] for t in tasks})

    def test_skipping_a_task_that_is_still_assigned_fails(self):
        with self.assertRaises(config.ConfigError):
            config.bind_tasks(self.catalog, load(skip=["kubeadm-confirm"]))

    def test_assign_to_an_unknown_task_fails(self):
        with self.assertRaises(config.ConfigError):
            config.bind_tasks(self.catalog, load(assign={"no-such-task": "chielo"}))

    def test_assign_to_an_unknown_person_fails(self):
        with self.assertRaises(config.ConfigError):
            config.bind_tasks(self.catalog, load(assign={"sunset-prs": "nobody"}))

    def test_a_repeating_task_needs_an_end(self):
        bad = {"tasks": [{"id": "x", "title": "X", "due": "start", "owner": "lead", "repeats": "Weekly"}]}
        path = config.CATALOG
        try:
            config.CATALOG = config.ROOT / "tests" / "_bad_catalog.yaml"
            config.CATALOG.write_text(yaml.safe_dump(bad))
            with self.assertRaises(config.ConfigError):
                config.load_catalog()
        finally:
            config.CATALOG.unlink(missing_ok=True)
            config.CATALOG = path

    def test_an_unknown_key_date_in_the_config_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp) / "v9.99"
            d.mkdir()
            text = (V138 / "release.yaml").read_text().replace("  docs-freeze: 2026-12-03", "  thaw: 2026-12-03")
            (d / "release.yaml").write_text(text)
            with self.assertRaises(config.ConfigError):
                config.load_release(d)

    def test_tasks_come_out_in_due_order(self):
        tasks = config.bind_tasks(self.catalog, load())
        order = [t["_due"]["sort"] for t in tasks]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
