"""CLI for doc-vcard-parser."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import deduplicate, parse_vcards, to_csv, validate_card


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-vcard-parser", description="Parse and export vCard contacts."
    )
    p.add_argument("vcf", nargs="?", default="-", type=Path)
    p.add_argument("--format", choices=["json", "csv", "text"], default="json")
    p.add_argument("--dedupe", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = sys.stdin.read() if str(args.vcf) == "-" else args.vcf.read_text(encoding="utf-8")
        cards = parse_vcards(text)
        if args.dedupe:
            cards = deduplicate(cards)["unique"]
        for card in cards:
            card["issues"] = validate_card(card)
        if args.format == "csv":
            sys.stdout.write(to_csv(cards))
        elif args.format == "json":
            print(json.dumps(cards, indent=2, default=str))
        else:
            for card in cards:
                print(
                    f"{card.get('fn', '?')} emails={card.get('emails', [])} issues={card['issues']}"
                )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
