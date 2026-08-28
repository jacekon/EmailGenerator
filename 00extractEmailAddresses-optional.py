"""
Extracts email addresses from all .eml files in a folder, deduplicates, and saves to a text file.

Usage:
    python 00extractEmailAddresses-optional.py [input_dir] [output_file] [options]

Arguments:
    input_dir    Directory containing .eml files (default: eml-input-folder)
    output_file  Output file with one email per line (default: emails.txt)

Options:
    --include-body      Also scan message bodies for email-like strings (slower, more noise)
    --recursive         Recurse into subdirectories
    --no-sort           Do not sort output (still unique)
    --keep-duplicates   Keep duplicates in output

Example:
    python 00extractEmailAddresses-optional.py
    python 00extractEmailAddresses-optional.py ./my-emails emails.txt --include-body --recursive
"""

import argparse
import re
import sys
from pathlib import Path
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses

DEFAULT_INPUT_DIR = "eml-input-folder"
DEFAULT_OUTPUT_FILE = "00emails.txt"

ADDRESS_HEADERS = [
    "from", "to", "cc", "bcc", "reply-to", "sender",
    "resent-from", "resent-to", "resent-cc", "resent-bcc", "delivered-to"
]

EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+\-']+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")

def normalize_email(addr: str) -> str | None:
    if not addr:
        return None
    a = addr.strip()
    # Remove common wrappers
    if a.lower().startswith("mailto:"):
        a = a[7:]
    # Trim surrounding punctuation often found in text
    a = a.strip(" <>(),;:\"'[]")
    a = a.rstrip(".,;:")  # trailing punctuation at end of sentence
    a = a.lower()
    # Quick sanity check
    if "@" not in a or a.count("@") != 1:
        return None
    # Very long or control chars are suspicious
    if len(a) > 254 or any(ord(c) < 32 for c in a):
        return None
    return a

def extract_addresses_from_headers(msg) -> set[str]:
    found: set[str] = set()
    for header in ADDRESS_HEADERS:
        values = msg.get_all(header, [])
        if not values:
            continue
        pairs = getaddresses([str(v) for v in values])
        for _, email_addr in pairs:
            norm = normalize_email(email_addr)
            if norm:
                found.add(norm)
    return found

def extract_from_nested_messages(msg) -> set[str]:
    found: set[str] = set()
    for part in msg.walk():
        ctype = part.get_content_type()
        if ctype == "message/rfc822" or part.get_content_maintype() == "message":
            payload = part.get_payload()
            if isinstance(payload, list):
                for nested in payload:
                    found |= extract_all_from_message(nested, include_body=False)
            else:
                try:
                    found |= extract_all_from_message(payload, include_body=False)
                except Exception:
                    pass
    return found

def extract_addresses_from_body(msg) -> set[str]:
    found: set[str] = set()
    for part in msg.walk():
        if part.get_content_maintype() == "text":
            try:
                text = part.get_content()
            except Exception:
                try:
                    text = part.get_payload(decode=True)
                    if isinstance(text, (bytes, bytearray)):
                        text = text.decode(part.get_content_charset() or "utf-8", errors="replace")
                except Exception:
                    text = None
            if isinstance(text, str) and text:
                for raw in EMAIL_REGEX.findall(text):
                    norm = normalize_email(raw)
                    if norm:
                        found.add(norm)
    return found

def extract_all_from_message(msg, include_body: bool) -> set[str]:
    found = set()
    found |= extract_addresses_from_headers(msg)
    found |= extract_from_nested_messages(msg)
    if include_body:
        found |= extract_addresses_from_body(msg)
    return found

def iter_eml_files(input_dir: Path, recursive: bool):
    if recursive:
        yield from (p for p in input_dir.rglob("*.eml") if p.is_file())
    else:
        yield from (p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() == ".eml")

def main():
    parser = argparse.ArgumentParser(
        description="Extract email addresses from .eml files in a folder."
    )
    parser.add_argument("input_dir", nargs="?", default=DEFAULT_INPUT_DIR, help="Path to directory containing .eml files")
    parser.add_argument("output_file", nargs="?", default=DEFAULT_OUTPUT_FILE, help="Path to output file (one email per line)")
    parser.add_argument("--include-body", action="store_true", help="Also scan message bodies for email-like strings")
    parser.add_argument("--recursive", action="store_true", help="Recurse into subdirectories") 
    parser.add_argument("--no-sort", dest="sort", action="store_false", default=True,
                        help="Do not sort output (still unique)")
    parser.add_argument("--keep-duplicates", action="store_true", 
                        help="Keep duplicates in output (disables uniqueness)")
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    if not input_dir.is_dir():
        print(f"Error: {input_dir} is not a directory", file=sys.stderr)
        sys.exit(1)

    all_addresses: set[str] | list[str]
    if args.keep_duplicates:
        all_addresses = []
    else:
        all_addresses = set()

    total_files = 0
    parsed_files = 0

    for eml_path in iter_eml_files(input_dir, args.recursive):
        total_files += 1
        try:
            with eml_path.open("rb") as f:
                msg = BytesParser(policy=policy.default).parse(f)
            addrs = extract_all_from_message(msg, include_body=args.include_body)
            if args.keep_duplicates:
                if addrs:
                    all_addresses.extend(sorted(addrs))  # deterministic order per file
            else:
                all_addresses |= addrs
            parsed_files += 1
        except Exception as e:
            print(f"Warning: Failed to parse {eml_path}: {e}", file=sys.stderr)

    if args.keep_duplicates:
        out_list = all_addresses
    else:
        out_list = list(all_addresses)
        if args.sort:
            out_list.sort()

    out_path = Path(args.output_file)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as f:
        for addr in out_list:
            f.write(addr + "\n")

    print(f"Processed {parsed_files}/{total_files} files; wrote {len(out_list)} emails to {out_path}")

if __name__ == "__main__":
    main()
