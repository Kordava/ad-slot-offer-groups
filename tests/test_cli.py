"""Verify exact grouping and deterministic quote ordering through the installed CLI."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "examples/offers.csv"


def group(path):
    """Run the installed command against a CSV file."""
    return subprocess.run(
        ["ad-slot-offer-groups", str(path)], capture_output=True, text=True, timeout=5,
    )


class OfferTests(unittest.TestCase):
    """Exercise numerical equality and distinct slot profiles."""

    def test_exact_profiles_original_prices_and_input_permutation(self):
        """Keep equal profiles together while separating a same-total shifted profile."""
        result = group(FIXTURE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            dict(profile=["0", "2", "1"], offers=[dict(id="C", price="145.00")]),
            dict(profile=["1.00", "2", "0"], offers=[
                dict(id="A", price="150.00"), dict(id="B", price="165.75"),
            ]),
        ])
        header, *rows = FIXTURE.read_text().splitlines()
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "reversed.csv"
            source.write_text("\n".join([header, *reversed(rows)]) + "\n")
            reversed_result = group(source)
        self.assertEqual(result.stdout, reversed_result.stdout)

    def test_difference_beyond_float_precision_remains_visible(self):
        """Keep profiles distinct even when binary floating point would merge them."""
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "close.csv"
            source.write_text("offer_id,slot_1,slot_2,slot_3,price\n"
                              "X,1.00000000000000000001,0,0,12.00\nY,1,0,0,13\n")
            result = group(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([row["offers"][0]["id"] for row in json.loads(result.stdout)], ["Y", "X"])
