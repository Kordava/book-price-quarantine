"""Book Price Quarantine."""
import argparse
import json
import sys
from pathlib import Path
import csv
import io
from decimal import Decimal


def run(data):
    """Filter and export quarantined offers after applying manager review marks."""
    limit = data["limit_percent"]
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("limit_percent must be between 1 and 100")
    marked = set(data.get("reviewed", []))
    filter_by = data.get("filter", "all")
    if filter_by not in ("all", "reviewed", "pending"):
        raise ValueError("unknown review filter")
    queue = {}
    seen = set()
    for offer in data["offers"]:
        book, old, new = offer["id"], offer["old"], offer["new"]
        if book in seen or type(old) is not int or type(new) is not int or old <= 0 or new < 0:
            raise ValueError(f"duplicate offer or invalid price: {book}")
        seen.add(book)
        scaled_discount = (old - new) * 100
        if scaled_discount >= old * limit:
            queue[book] = dict(id=book, discount_percent=f"{Decimal(scaled_discount) / old:.2f}",
                               reason=f"discount >= {limit}%", reviewed=book in marked)
    if marked - queue.keys():
        raise ValueError("review mark requires a quarantined offer")
    chosen = [row for row in queue.values() if filter_by == "all" or
              row["reviewed"] == (filter_by == "reviewed")]
    output = io.StringIO()
    writer = csv.DictWriter(output, ["id", "discount_percent", "reason", "reviewed"], lineterminator="\n")
    writer.writeheader()
    writer.writerows(chosen)
    return {"quarantined": len(queue), "filtered": chosen, "csv": output.getvalue()}


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
