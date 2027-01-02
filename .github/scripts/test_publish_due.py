"""python3 -m unittest discover -s .github/scripts"""
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from publish_due import run, seconds_to_next

ROOT = Path(__file__).resolve().parents[2]
AT = datetime.fromisoformat("2027-01-07T18:30:00+05:30")


class PublishDue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        shutil.copy(ROOT / "index.html", self.root)
        self.before = (self.root / "index.html").read_text(encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def piece(self, name="test", at=AT, shelf="series", href=None):
        url = f"/work/{name}.html"
        folder = self.root / "_scheduled" / name
        (folder / "files/work/img").mkdir(parents=True)
        (folder / f"files{url}").write_text("page")
        (folder / f"files/work/img/{name}.png").write_text("image")
        (folder / "card.html").write_text(f'<a class="item" href="{href or url}">{name}</a>\n')
        at = at if isinstance(at, str) else at.isoformat()
        (folder / "publish.json").write_text(json.dumps({"at": at, "url": url, "shelf": shelf}))
        return folder

    def home(self):
        return (self.root / "index.html").read_text(encoding="utf-8")

    def test_nothing_waiting(self):
        self.assertEqual(run(self.root, AT), ([], []))

    def test_one_second_early_changes_nothing(self):
        folder = self.piece()
        self.assertEqual(run(self.root, AT - timedelta(seconds=1)), ([], []))
        self.assertTrue(folder.exists())
        self.assertFalse((self.root / "work").exists())
        self.assertEqual(self.home(), self.before)

    def test_on_time_moves_files_and_adds_card_once(self):
        folder = self.piece()
        self.assertEqual(run(self.root, AT), (["/work/test.html"], []))
        self.assertFalse(folder.exists())
        self.assertTrue((self.root / "work/test.html").is_file())
        self.assertTrue((self.root / "work/img/test.png").is_file())
        card = '      <a class="item" href="/work/test.html">test</a>\n'
        self.assertEqual(self.home().replace(card, "", 1), self.before)
        shelf = self.home().split('id="series"')[1].split('<div class="grid two">\n')[1]
        self.assertTrue(shelf.startswith(card))
        self.assertEqual(run(self.root, AT), ([], []))

    def test_two_due_newest_on_top(self):
        self.piece("a-newer", AT)
        self.piece("b-older", AT - timedelta(days=1))
        self.assertEqual(run(self.root, AT)[0], ["/work/b-older.html", "/work/a-newer.html"])
        self.assertLess(self.home().index("a-newer"), self.home().index("b-older"))

    def test_next_release_within_a_day(self):
        self.assertIsNone(seconds_to_next(self.root, AT))
        self.piece("a-later", AT + timedelta(hours=2))
        self.piece("b-first", AT)
        self.piece("c-broken", AT - timedelta(hours=1), shelf="nowhere")
        self.assertIsNone(seconds_to_next(self.root, AT - timedelta(hours=25)))
        self.assertEqual(seconds_to_next(self.root, AT - timedelta(hours=3)), 10800)
        self.assertEqual(seconds_to_next(self.root, AT - timedelta(milliseconds=1)), 1)
        self.assertEqual(seconds_to_next(self.root, AT + timedelta(minutes=5)), 0)

    def test_check_changes_nothing(self):
        folder = self.piece()
        self.assertEqual(run(self.root, AT, check=True), ([], []))
        self.assertTrue(folder.exists())

    def test_bad_piece_is_reported_and_does_not_stop_the_good_one(self):
        self.piece("a-no-offset", "2027-01-07T18:30:00")
        self.piece("b-no-shelf", shelf="nowhere")
        self.piece("c-wrong-link", href="/work/other.html")
        self.piece("d-good")
        released, problems = run(self.root, AT)
        self.assertEqual(released, ["/work/d-good.html"])
        self.assertEqual(len(problems), 3)

    def test_never_overwrites_a_live_page(self):
        self.piece()
        (self.root / "work").mkdir()
        (self.root / "work/test.html").write_text("live")
        released, problems = run(self.root, AT)
        self.assertEqual((released, len(problems)), ([], 1))
        self.assertEqual((self.root / "work/test.html").read_text(), "live")


if __name__ == "__main__":
    unittest.main()
