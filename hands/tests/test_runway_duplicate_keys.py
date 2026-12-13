import sys, tempfile, unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "bin" / "lib"))
sys.path.insert(0, str(REPO / "hands" / "lib"))
from teeny_hands import hand, runway  # noqa: E402


class RunwayDuplicateKeyTest(unittest.TestCase):
    def load(self, tmp, text):
        Path(tmp, "runway.json").write_text(text)
        with mock.patch.object(hand, "state_dir", lambda: Path(tmp)):
            return runway.load()

    def test_a_measure_that_names_a_key_twice_is_unmeasured(self):
        # A plain json load keeps the last duplicate: a torn or hand-edited
        # state/runway.json naming tier, days or at twice read as whichever
        # value came last -- a fresh, uncut runway nobody measured.
        with tempfile.TemporaryDirectory() as tmp:
            for text in (
                '{"tier": "low", "tier": null, "days": 10, "at": 9999999999}',
                '{"tier": "low", "days": 10, "days": 100, "at": 9999999999}',
                '{"tier": null, "days": 100, "at": 1, "at": 9999999999}',
            ):
                with self.subTest(text=text):
                    self.assertIsNone(self.load(tmp, text))

    def test_an_unmeasured_runway_counts_as_the_low_tier(self):
        # Unreadable is the safe side: limits() falls to the low tier
        # instead of trusting the last tier the file named.
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "runway.json").write_text(
                '{"tier": "low", "tier": null, "days": 10, "at": 9999999999}')
            with mock.patch.object(hand, "state_dir", lambda: Path(tmp)), \
                    mock.patch.object(hand, "flag", lambda name, default: True), \
                    mock.patch.object(hand, "now", lambda: 9999999999.0):
                lim = runway.limits()
            self.assertEqual(lim["tier"], "low")
            self.assertFalse(lim["media"])

    def test_a_measure_with_no_repeated_key_still_loads(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = self.load(tmp, '{"tier": "low", "days": 10, "at": 9999999999}')
            self.assertEqual(state, {"tier": "low", "days": 10, "at": 9999999999})


if __name__ == "__main__":
    unittest.main()
