"""vCard 3.0/4.0 parsing, validation, deduplication, and CSV export."""

from __future__ import annotations

import csv
import io
import re


def unfold(text):
    lines = []
    for raw in str(text).replace("\r\n", "\n").split("\n"):
        if raw[:1] in {" ", "\t"} and lines:
            lines[-1] += raw[1:]
        elif raw.strip():
            lines.append(raw)
    return lines


def _unescape(value):
    return value.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";")


def parse_vcards(text):
    cards = []
    current = None
    for line in unfold(text):
        if line == "BEGIN:VCARD":
            current = {"emails": [], "phones": [], "urls": [], "raw": {}}
            continue
        if line == "END:VCARD":
            if current is not None:
                cards.append(current)
            current = None
            continue
        if current is None:
            continue
        head, _, value = line.partition(":")
        parts = head.split(";")
        key = parts[0].upper()
        params = parts[1:]
        value = _unescape(value)
        current["raw"].setdefault(key, []).append(value)
        if key == "FN":
            current["fn"] = value
        elif key == "N":
            comps = value.split(";")
            comps += [""] * (5 - len(comps))
            current["n"] = {
                "family": comps[0],
                "given": comps[1],
                "additional": comps[2],
                "prefix": comps[3],
                "suffix": comps[4],
            }
        elif key == "EMAIL":
            current["emails"].append(value)
        elif key == "TEL":
            current["phones"].append(value)
        elif key == "URL":
            current["urls"].append(value)
        elif key == "ORG":
            current["org"] = value.split(";")[0]
        elif key == "TITLE":
            current["title"] = value
        elif key == "VERSION":
            current["version"] = value
        elif key == "ADR":
            current["adr"] = value
        _ = params
    return cards


def validate_card(card):
    issues = []
    if not card.get("fn"):
        issues.append("missing-fn")
    if not card.get("version"):
        issues.append("missing-version")
    for email in card.get("emails", []):
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            issues.append(f"invalid-email:{email}")
    return issues


def deduplicate(cards):
    seen = {}
    unique, duplicates = [], []
    for card in cards or []:
        keys = {e.lower() for e in card.get("emails", [])}
        name_key = (card.get("fn") or "").strip().lower()
        fingerprint = sorted(keys)[0] if keys else name_key
        if fingerprint and fingerprint in seen:
            duplicates.append(card)
            continue
        if fingerprint:
            seen[fingerprint] = card
        unique.append(card)
    return {"unique": unique, "duplicates": duplicates}


def to_csv(cards):
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["fn", "family", "given", "email", "phone", "org", "title", "url"])
    for card in cards or []:
        n = card.get("n") or {}
        writer.writerow(
            [
                card.get("fn", ""),
                n.get("family", ""),
                n.get("given", ""),
                ";".join(card.get("emails", [])),
                ";".join(card.get("phones", [])),
                card.get("org", ""),
                card.get("title", ""),
                ";".join(card.get("urls", [])),
            ]
        )
    return buffer.getvalue()
