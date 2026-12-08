"""Group media offers by their exact numeric profile across three slots."""

import argparse
import csv
import json
import re
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

COLUMNS = ["offer_id", "slot_1", "slot_2", "slot_3", "price"]


def group_offers(stream):
    """Group whole quotes and order the groups and their members deterministically."""
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError(f"expected CSV header: {','.join(COLUMNS)}")
    groups = defaultdict(list)
    ids = set()
    for row in reader:
        if len(row) != len(COLUMNS):
            raise ValueError(f"line {reader.line_num}: expected {len(COLUMNS)} columns")
        offer_id, first, second, third, price = row
        if not offer_id.strip() or offer_id in ids:
            raise ValueError(f"line {reader.line_num}: offer IDs must be nonempty and unique")
        spellings = (first, second, third)
        if any(not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", text) for text in (*spellings, price)):
            raise ValueError(f"line {reader.line_num}: expected nonnegative decimal slots and price")
        profile = tuple(Decimal(text) for text in spellings)
        groups[profile].append((offer_id, spellings, price))
        ids.add(offer_id)

    result = []
    for _, offers in sorted(groups.items()):
        offers.sort()
        quotes = [dict(id=offer_id, price=price) for offer_id, _, price in offers]
        result.append(dict(profile=offers[0][1], offers=quotes))
    return result


def main():
    """Read one CSV of media offers and print grouped JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("offers", type=Path)
    args = parser.parse_args()
    try:
        with args.offers.open(encoding="utf-8", newline="") as source:
            result = group_offers(source)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
