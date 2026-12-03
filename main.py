"""Bitcoin Prediction Price Tomorrow — one short BTC price forecast.

Writes the forecast to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set) as exact bytes, with no trailing
newline. The text is validated against the competition gate before it is
written (UTF-8, 1-280 chars, not only whitespace), and the bytes are
read back and verified so a bad write fails loudly.
Standard library only, deterministic: the same forecast every run.

Forecast basis (live CoinGecko, 2026-12-03 ~14:38 UTC): BTC $53,437,
-10.1% in 24h, -12.1% in 7d, 24h range $50,923-$60,003, 24h volume
$78.3B. Target close: December 6, 2026 (the day after entries close).
"""

import hashlib
import os
from pathlib import Path

TEXT = (
    "Bitcoin closes December 6 at $55,500. The -10% flush to $50,923 "
    "cleared leveraged longs on $78B volume \u2014 capitulation, not a "
    "slow bleed \u2014 and buyers defended $50K. Weekend short-covering "
    "lifts it to the $55K shelf. Wrong if $50,923 breaks again; then "
    "$48,000. Room: \u00b1$2,000."
)

MIN_CHARS = 1
MAX_CHARS = 280


def validate_entry(text: str) -> None:
    """Check the forecast against the competition gate."""
    # UTF-8 validity: the exact bytes must round-trip through UTF-8.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise SystemExit("gate failed: text is not valid UTF-8")
    if encoded.decode("utf-8") != text:
        raise SystemExit("gate failed: UTF-8 round-trip mismatch")
    # No control characters.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise SystemExit("gate failed: control character present")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS) or not text.strip():
        raise SystemExit("gate failed: length out of range")
    if text != text.strip():
        raise SystemExit("gate failed: edge whitespace present")
    # No invisible characters: zero-width space or BOM would hide
    # inside the forecast while looking like plain text.
    if any(ord(ch) in (0x200B, 0xFEFF) for ch in text):
        raise SystemExit("gate failed: invisible character present")
    if "$" not in text or "December 6" not in text:
        raise SystemExit("gate failed: must name a USD price and the close")


def main() -> None:
    validate_entry(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = TEXT.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise SystemExit("content mismatch on read-back")
    if hashlib.sha256(back).hexdigest() != expected_sha:
        raise SystemExit("sha256 mismatch on read-back")
    if back.decode("utf-8") != TEXT:
        raise SystemExit("decoded read-back differs from expected text")
    print("wrote %d chars, sha256 %s" % (len(TEXT), expected_sha))


if __name__ == "__main__":
    main()
