"""Exercise the deployed lock and journal writer on each supported OS."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/secondary-school-lecture-slide/scripts"
sys.path.insert(0, str(SCRIPTS))
import edrp
from file_lock import file_lock


class PortableLockTests(unittest.TestCase):
    def test_separate_process_waits_for_lock(self):
        worker = """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from file_lock import file_lock
lock, ready, acquired = map(Path, sys.argv[2:])
ready.touch()
with file_lock(lock):
    acquired.touch()
"""
        with TemporaryDirectory() as tmp:
            path, ready, acquired = (Path(tmp) / n for n in ("ledger.lock", "ready", "acquired"))
            process = None
            try:
                with file_lock(path):
                    process = subprocess.Popen([sys.executable, "-B", "-c", worker, str(SCRIPTS),
                                                str(path), str(ready), str(acquired)])
                    deadline = monotonic() + 5
                    while not ready.exists() and process.poll() is None and monotonic() < deadline:
                        sleep(0.01)
                    self.assertTrue(ready.is_file())
                    with self.assertRaises(subprocess.TimeoutExpired):
                        process.wait(timeout=0.2)
                    self.assertFalse(acquired.exists())
                self.assertEqual(process.wait(timeout=6), 0)
                self.assertTrue(acquired.is_file())
            finally:
                if process is not None and process.poll() is None:
                    process.kill()
                    process.wait()

    def test_replace_existing_journal_with_utf8_content(self):
        with TemporaryDirectory() as tmp:
            journal = Path(tmp) / "bài giảng.json"
            edrp.store(journal, {"notes": "vòng trước"})
            edrp.store(journal, {"notes": "đã duyệt"})
            self.assertEqual(edrp.read(journal), {"notes": "đã duyệt"})
            self.assertEqual(set(journal.parent.iterdir()), {journal})
