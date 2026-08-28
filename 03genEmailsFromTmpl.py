"""
Generates personalized email templates from a list of email addresses and a .emltpl template.
Handles first.last@company.com format (with optional middle name). Skips others.

Usage:
    python 03genEmailsFromTmpl.py [emails_file] [template_file] [output_dir]

Arguments:
    emails_file    Input file with one email per line (default: 02emails-distinct-filtered.txt)
    template_file  .emltpl template with {name}, {lastname}, {emailaddress} placeholders (default: Campaign-email-template.emltpl)
    output_dir     Directory to write generated templates to (default: output_emails)

Output:
    output_dir/<First>_<Last>.emltpl  — one file per recipient
    skipped_emails.txt                — addresses that didn't match expected format

Template placeholders:
    {name}          First name
    {lastname}      Last name
    {emailaddress}  Full email address

Example template content (Campaign-email-template.emltpl):
    To:  {emailaddress}
    Subject: Hi {name}, help us shape the future!

    Dear {name} {lastname},

    We'd love your feedback.

    Best regards,
    The Team

Example:
    python 03genEmailsFromTmpl.py
    python 03genEmailsFromTmpl.py my-emails.txt my-template.emltpl my-output/
"""
import os
import re
import sys

DEFAULT_EMAILS_FILE = "02emails-distinct-filtered.txt"
DEFAULT_TEMPLATE_FILE = "Campaign-email-template.emltpl"
DEFAULT_OUTPUT_DIR = "output_emails"
SKIPPED_EMAILS_FILE = "skipped_emails.txt"

EMAILS_FILE = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_EMAILS_FILE
TEMPLATE_FILE = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_TEMPLATE_FILE
OUTPUT_DIR = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_OUTPUT_DIR

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Read the email template
with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
    email_template = f.read()

# Read email addresses
with open(EMAILS_FILE, "r", encoding="utf-8") as f:
    emails = [line.strip() for line in f if line.strip()]

generated_files = []
skipped_emails = []

# Matches first.last@company.com with any number of middle names; first name = first segment, last name = last segment before @
email_pattern = re.compile(r"^([a-zA-Z][a-zA-Z-]*)(?:\.[a-zA-Z][a-zA-Z-]*)*\.([a-zA-Z][a-zA-Z-]*[0-9]*)@([a-zA-Z]+)\.com$", re.IGNORECASE)

for email in emails:
    email = email.strip()
    match = email_pattern.match(email)

    if match:
        first, last, company = match.groups()
        first = "-".join(p.capitalize() for p in first.split("-"))
        last = "-".join(p.capitalize() for p in last.split("-"))

        email_content = email_template.replace("{name}", first) \
                                      .replace("{lastname}", last) \
                                      .replace("{emailaddress}", email)

        output_filename = f"{OUTPUT_DIR}/{first}_{last}.emltpl"
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(email_content)

        generated_files.append(output_filename)
    else:
        skipped_emails.append(email)

print(f"Generated {len(generated_files)} email templates in '{OUTPUT_DIR}'.")

if skipped_emails:
    print(f"\nSkipped {len(skipped_emails)} emails due to formatting issues:")
    for e in skipped_emails:
        print(f"  - {e}")

    with open(SKIPPED_EMAILS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(skipped_emails))

    print(f"\nSkipped emails saved to '{SKIPPED_EMAILS_FILE}'.")
