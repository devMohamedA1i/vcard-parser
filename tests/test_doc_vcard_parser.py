from doc_vcard_parser import deduplicate, parse_vcards, to_csv, validate_card
from doc_vcard_parser.cli import main

VCARD = (
    "BEGIN:VCARD\r\nVERSION:4.0\r\nFN:Ada Lovelace\r\n"
    "N:Lovelace;Ada;;;\r\nEMAIL;TYPE=work:ada@example.com\r\n"
    "TEL:+44 20 7946 0958\r\nORG:Analytical Engines Ltd\r\nTITLE:Programmer\r\n"
    "URL:https://example.com/ada\r\nEND:VCARD\r\n"
    "BEGIN:VCARD\r\nVERSION:3.0\r\nFN:Ada Clone\r\n"
    "EMAIL:ada@example.com\r\nEND:VCARD\r\n"
)


def test_parse_validate_dedupe_csv():
    cards = parse_vcards(VCARD)
    assert len(cards) == 2
    assert cards[0]["n"]["given"] == "Ada"
    assert cards[0]["emails"] == ["ada@example.com"]
    assert validate_card(cards[0]) == []
    result = deduplicate(cards)
    assert len(result["unique"]) == 1
    assert len(result["duplicates"]) == 1
    assert "ada@example.com" in to_csv(result["unique"])


def test_cli(tmp_path, capsys):
    vcf = tmp_path / "contacts.vcf"
    vcf.write_text(VCARD)
    assert main([str(vcf), "--format", "csv", "--dedupe"]) == 0
    out = capsys.readouterr().out
    assert "Ada Lovelace" in out and "Ada Clone" not in out
