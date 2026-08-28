"""
Reads a file containing email addresses (one per line or semicolon-separated),
removes duplicates, and writes the unique sorted addresses to an output file.

Usage:
    python 01deduplicateEmails.py [input_file] [output_file]

Arguments:
    input_file   Path to the input file (default: 00emails.txt)
    output_file  Path to the output file (default: 01emails-distinct.txt)

Example:
    python 01deduplicateEmails.py                                  # 00emails.txt -> 01emails-distinct.txt
    python 01deduplicateEmails.py my_list.txt                      # my_list.txt -> 01emails-distinct.txt
    python 01deduplicateEmails.py my_list.txt output.txt           # my_list.txt -> output.txt
"""
import sys

DEFAULT_INPUT_FILE = "00emails.txt"
DEFAULT_OUTPUT_FILE = "01emails-distinct.txt"

def extract_emails(file_path):
    emails = set()
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            extracted_emails = [email.strip() for email in line.split(';') if email.strip()]
            emails.update(extracted_emails)
    return emails

def save_emails(emails, output_file):
    with open(output_file, 'w', encoding='utf-8') as file:
        for email in sorted(emails):
            file.write(email + '\n')

def main():
    input_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT_FILE
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        output_file = DEFAULT_OUTPUT_FILE
    unique_emails = extract_emails(input_file)
    save_emails(unique_emails, output_file)
    print(f"Processed {len(unique_emails)} unique emails. Saved to {output_file}.")

if __name__ == "__main__":
    main()
