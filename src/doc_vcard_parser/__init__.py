"""vCard contact parsing."""

from .core import deduplicate, parse_vcards, to_csv, validate_card

__version__ = "0.1.0"
__all__ = ["deduplicate", "parse_vcards", "to_csv", "validate_card"]
