"""Ticks in the Tracking issue survive a regenerate. Run: python -m unittest discover tests"""

import unittest

from gen import config, render


class TickPreservation(unittest.TestCase):
    def setUp(self):
        catalog = config.load_catalog()
        self.cfg = config.load_release(config.ROOT / "releases" / "v1.38")
        self.tasks = config.bind_tasks(catalog, self.cfg)

    def test_ticks_kept_and_text_rewritten(self):
        first = render.issue_body(self.cfg, self.tasks, None)
        self.assertFalse(any(render.ticks(first).values()))
        ids = [t["id"] for t in self.tasks]
        ticked = first.replace("- [ ] ", "- [x] ", 1)  # Lead ticks the first task
        # Lead also edits the task text by hand; the generator rewrites it.
        ticked = ticked.replace(self.tasks[0]["title"], "edited by hand", 1)
        self.assertIn("edited by hand", ticked)
        again = render.issue_body(self.cfg, self.tasks, None, ticked)
        state = render.ticks(again)
        self.assertTrue(state[ids[0]])
        self.assertEqual(sum(state.values()), 1)
        self.assertNotIn("edited by hand", again)

    def test_every_task_has_a_marker(self):
        body = render.issue_body(self.cfg, self.tasks, None)
        self.assertEqual(set(render.ticks(body)), {t["id"] for t in self.tasks})

    def test_removed_task_drops_its_tick(self):
        body = render.issue_body(self.cfg, self.tasks, None).replace("- [ ] ", "- [x] ")
        again = render.issue_body(self.cfg, self.tasks[1:], None, body)
        self.assertNotIn(self.tasks[0]["id"], render.ticks(again))


if __name__ == "__main__":
    unittest.main()
