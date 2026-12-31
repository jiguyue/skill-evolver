import json
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

scripts = Path(__file__).resolve().parents[1] / "skills/skill-evolver/scripts"
sys.path.insert(0, str(scripts))
from monitor import process, WEEK


class MonitorTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "skills"
        self.state = Path(tmp.name) / "state"
        for name in ["a", "b"]:
            folder = self.root / name
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: example\n---\n", encoding="utf8")

    def event(self, action, name=None, now=0):
        return process(self.root, self.state, action, name, now)

    def test_schedule(self):
        self.assertEqual(self.event("tick")["checks"], {"a": [], "b": []})
        self.event("scan", now=100)
        self.assertEqual(self.event("tick", now=WEEK-1)["status"], "not due")
        self.assertEqual(self.event("tick", now=WEEK)["reason"], "weekly")
        self.assertEqual(len(self.event("history")), 3)

    def test_streak(self):
        for name in "aab":
            self.assertNotIn("reason", self.event("failure", name))
        self.event("success", "b")
        self.assertEqual(self.event("failure", "b")["streak"], 1)
        self.assertEqual(self.event("failure", "a")["checks"], {"a": []})
        self.assertEqual(self.event("failure", "a")["streak"], 4)
        self.event("success", "a")
        for _ in range(3):
            self.event("failure", "a")
        self.assertEqual(len(self.event("history")), 2)

    def test_concurrent(self):
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda _: self.event("failure", "a"), range(5)))
        self.assertEqual(len(self.event("history")), 1)

    def test_read_only(self):
        path = self.root / "a/SKILL.md"
        data = b"[bad](missing.md)\n[x](../outside)"
        path.write_bytes(data)
        self.assertEqual(len(self.event("scan")["checks"]["a"]), 3)
        self.assertEqual(path.read_bytes(), data)
        with self.assertRaises(ValueError):
            self.event("failure", "../a")
        with self.assertRaises(ValueError):
            process(self.root, self.root, "scan")

    def test_adapter(self):
        adapter = self.state.parent / "review.py"
        adapter.write_text("import sys\nfrom pathlib import Path\n"
                           "Path(__file__).with_suffix('.json').write_bytes(sys.stdin.buffer.read())")
        cmd = [sys.executable, str(scripts / "monitor.py"), "--root", str(self.root),
               "--state", str(self.state), "--review", str(adapter), "tick"]
        subprocess.run(cmd, check=True, capture_output=True)
        out = adapter.with_suffix(".json")
        self.assertEqual(json.loads(out.read_bytes())["reason"], "weekly")
        out.unlink()
        subprocess.run(cmd, check=True, capture_output=True)
        self.assertFalse(out.exists())

    def test_wrapper(self):
        for n in range(3):
            result = subprocess.run([sys.executable, str(scripts / "monitor.py"),
                "--root", str(self.root), "--state", str(self.state), "run", "a",
                "--", sys.executable, "-c", "print(42);exit(7)"], capture_output=True)
            self.assertEqual(result.returncode, 7, result.stderr)
            self.assertEqual(result.stdout.strip(), b"42")
        self.assertEqual(json.loads(result.stderr)["reason"], "three_failures")


if __name__ == "__main__":
    unittest.main()
