# doc-vcard-parser

RFC-6350 vCard contact parser and validator with deduplication (by email/name) and CSV export. Written in Python for document parsing, diffing, and publishing, it runs locally and its test suite is fully testable offline.

## Problem

Contact files from phones and CRMs need cleaning before import. This parser handles folding, structured N/ADR components, and duplicate detection.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Parse contacts to JSON:

```bash
doc-vcard-parser contacts.vcf --format json
```

3. Dedupe and export CSV:

```bash
doc-vcard-parser contacts.vcf --dedupe --format csv
```

## Architecture

Lines unfold continuation spaces; FN/N/EMAIL/TEL/URL/ORG/TITLE/VERSION/ADR map to fields with email/phone/url lists. Validation flags missing FN/VERSION and malformed emails. Dedupe keys on first email, else normalized name.

## Usage

```python
from doc_vcard_parser import parse_vcards, to_csv

cards = parse_vcards(text)
print(to_csv(cards))
```

CLI flags: positional `vcf` (or `-`), `--format {json,csv,text}`, and `--dedupe`.

## License

Apache-2.0. See [LICENSE](LICENSE).
