"""
Removes email addresses from a target file if they appear in any exclusion files
(e.g. previous campaign batches), preventing duplicate outreach.

Usage:
    python 02filterEmailsFromPreviousCampaign-optional.py [input_file] [exclude_file1 ...]

Arguments:
    input_file     File to filter (default: 01emails-distinct.txt)
    exclude_file1+ Files containing addresses to exclude (default: all *.txt files
                   inside ./emails-used-in-previous-campaigns/)

Output:
    <input_file>-filtered.txt or 02emails-distinct-filtered.txt when using defaults

Examples:
    python 02filterEmailsFromPreviousCampaign-optional.py
    python 02filterEmailsFromPreviousCampaign-optional.py emails-distinct.txt
    python 02filterEmailsFromPreviousCampaign-optional.py emails-distinct.txt old1.txt old2.txt
"""

import sys
import os
from typing import Set, List

DEFAULT_INPUT_FILE = "01emails-distinct.txt"
DEFAULT_OUTPUT_FILE = "02emails-distinct-filtered.txt"
DEFAULT_EXCLUDE_DIR = "emails-used-in-previous-campaigns"


def read_emails_from_file(file_path: str) -> Set[str]:
    emails = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                email = line.strip()
                if email:
                    emails.add(email.lower())
    except FileNotFoundError:
        print(f"Warning: File '{file_path}' not found. Skipping...")
    except Exception as e:
        print(f"Error reading file '{file_path}': {e}")
    return emails


def save_emails_to_file(emails: Set[str], output_file: str, original_emails: List[str]) -> None:
    case_mapping = {email.lower(): email for email in original_emails}
    with open(output_file, 'w', encoding='utf-8') as file:
        for email in sorted(emails):
            file.write(case_mapping.get(email, email) + '\n')


def main():
    target_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT_FILE

    if len(sys.argv) > 2:
        exclude_files = sys.argv[2:]
    else:
        if os.path.isdir(DEFAULT_EXCLUDE_DIR):
            exclude_files = [
                os.path.join(DEFAULT_EXCLUDE_DIR, f)
                for f in os.listdir(DEFAULT_EXCLUDE_DIR)
                if f.endswith('.txt')
            ]
        else:
            exclude_files = []

    if not os.path.exists(target_file):
        print(f"Error: Target file '{target_file}' not found.")
        sys.exit(1)

    print(f"Target file: {target_file}")
    if exclude_files:
        print(f"Exclude files: {', '.join(exclude_files)}")
    else:
        print("No exclusion files found — output will match input.")

    original_emails: List[str] = []
    target_emails: Set[str] = set()
    try:
        with open(target_file, 'r', encoding='utf-8') as file:
            for line in file:
                email = line.strip()
                if email:
                    original_emails.append(email)
                    target_emails.add(email.lower())
    except Exception as e:
        print(f"Error reading target file '{target_file}': {e}")
        sys.exit(1)

    print(f"Found {len(target_emails)} email addresses in target file.")

    emails_to_exclude: Set[str] = set()
    for exclude_file in exclude_files:
        file_emails = read_emails_from_file(exclude_file)
        emails_to_exclude.update(file_emails)
        print(f"Loaded {len(file_emails)} email addresses from '{exclude_file}'")

    print(f"Total emails to exclude: {len(emails_to_exclude)}")

    filtered_emails = target_emails - emails_to_exclude
    removed_count = len(target_emails) - len(filtered_emails)

    base_name, ext = os.path.splitext(target_file)
    output_file = DEFAULT_OUTPUT_FILE if target_file == DEFAULT_INPUT_FILE else f"{base_name}-filtered{ext}"
    save_emails_to_file(filtered_emails, output_file, original_emails)

    print(f"\nSummary:")
    print(f"  Original emails:    {len(target_emails)}")
    print(f"  Duplicates removed: {removed_count}")
    print(f"  Unique emails:      {len(filtered_emails)}")
    if len(target_emails) > 0:
        print(f"  Reduction:          {removed_count / len(target_emails) * 100:.1f}%")
    print(f"  Saved to:           {output_file}")


if __name__ == "__main__":
    main()
