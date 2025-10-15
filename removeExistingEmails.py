#!/usr/bin/env python3
"""
This script removes email addresses from a target file if they exist in other specified files.
Each file should contain one email address per line.

Usage:
    python removeExistingEmails.py target_file.txt exclude_file1.txt exclude_file2.txt ...

The script will create a new file with the suffix '_filtered.txt' containing only the unique emails.
"""

import sys
import os
from typing import Set, List

def read_emails_from_file(file_path: str) -> Set[str]:
    """
    Read email addresses from a file and return them as a set.
    Each line should contain one email address.
    """
    emails = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                email = line.strip()
                if email:  # Skip empty lines
                    emails.add(email.lower())  # Convert to lowercase for case-insensitive comparison
    except FileNotFoundError:
        print(f"Warning: File '{file_path}' not found. Skipping...")
    except Exception as e:
        print(f"Error reading file '{file_path}': {e}")
    
    return emails

def save_emails_to_file(emails: Set[str], output_file: str, original_emails: List[str]) -> None:
    """
    Save the filtered emails to a new file, preserving original case.
    """
    # Create a mapping from lowercase to original case
    case_mapping = {email.lower(): email for email in original_emails}
    
    with open(output_file, 'w', encoding='utf-8') as file:
        for email in sorted(emails):
            # Use original case if available, otherwise use the lowercase version
            original_case_email = case_mapping.get(email, email)
            file.write(original_case_email + '\n')

def main():
    if len(sys.argv) < 3:
        print("Usage: python removeExistingEmails.py target_file.txt exclude_file1.txt [exclude_file2.txt ...]")
        print("\nExample:")
        print("  python removeExistingEmails.py new_emails.txt existing_batch1.txt existing_batch2.txt")
        sys.exit(1)
    
    target_file = sys.argv[1]
    exclude_files = sys.argv[2:]
    
    # Check if target file exists
    if not os.path.exists(target_file):
        print(f"Error: Target file '{target_file}' not found.")
        sys.exit(1)
    
    print(f"Target file: {target_file}")
    print(f"Exclude files: {', '.join(exclude_files)}")
    
    # Read emails from target file (preserve original case for output)
    original_emails = []
    target_emails = set()
    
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
    
    # Read emails from exclude files
    emails_to_exclude = set()
    for exclude_file in exclude_files:
        if os.path.exists(exclude_file):
            file_emails = read_emails_from_file(exclude_file)
            emails_to_exclude.update(file_emails)
            print(f"Loaded {len(file_emails)} email addresses from '{exclude_file}'")
        else:
            print(f"Warning: Exclude file '{exclude_file}' not found. Skipping...")
    
    print(f"Total emails to exclude: {len(emails_to_exclude)}")
    
    # Filter out existing emails
    filtered_emails = target_emails - emails_to_exclude
    removed_count = len(target_emails) - len(filtered_emails)
    
    print(f"Removed {removed_count} duplicate email addresses.")
    print(f"Remaining unique emails: {len(filtered_emails)}")
    
    # Generate output filename
    base_name, ext = os.path.splitext(target_file)
    output_file = f"{base_name}_filtered{ext}"
    
    # Save filtered emails
    save_emails_to_file(filtered_emails, output_file, original_emails)
    
    print(f"Filtered emails saved to: {output_file}")
    
    # Show some statistics
    if removed_count > 0:
        print("\nSummary:")
        print(f"  Original emails: {len(target_emails)}")
        print(f"  Duplicates removed: {removed_count}")
        print(f"  Unique emails: {len(filtered_emails)}")
        print(f"  Reduction: {removed_count/len(target_emails)*100:.1f}%")

if __name__ == "__main__":
    main()