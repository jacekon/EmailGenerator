#this script generates personalized email templates from a list of email addresses and a template file.
# It handles various email formats and skips improperly formatted emails, reporting them at the end.
import os
import re

# File paths
EMAILS_FILE = "ux_campaign_email_addresses_3rd_batch_distinct_filtered.txt"
TEMPLATE_FILE = "Help us shape the future of the SAP runtimes!.emltpl"
OUTPUT_DIR = "ux_output_emails"
SKIPPED_EMAILS_FILE = "ux_skipped_emails.txt"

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

# Regular expression to match email formats:
# - first.last@company.com
# - first.middle.last@company.com (ignores middle name)
# - first.last123@company.com (allows numbers after last name)
email_pattern = re.compile(r"^([a-zA-Z]+)\.(?:[a-zA-Z]+\.)?([a-zA-Z]+[0-9]*)@([a-zA-Z]+)\.com$", re.IGNORECASE)

# Process each email
for email in emails:
    email = email.strip()  # Remove extra spaces

    match = email_pattern.match(email)
    
    if match:
        first, last, company = match.groups()
        first = first.capitalize()
        last = last.capitalize()

        # Create personalized email content
        email_content = email_template.replace("{name}", first) \
                                      .replace("{lastname}", last) \
                                      .replace("{emailaddress}", email)

        # Save the new email file
        output_filename = f"{OUTPUT_DIR}/{first}_{last}.emltpl"
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(email_content)

        generated_files.append(output_filename)
    else:
        skipped_emails.append(email)

# Summary report
print(f"✅ Generated {len(generated_files)} email templates in '{OUTPUT_DIR}'.")

# Report and save skipped emails
if skipped_emails:
    print(f"\n Skipped {len(skipped_emails)} emails due to formatting issues.")
    
    # Print all skipped emails
    for e in skipped_emails:
        print(f" - {e}")

    # Save skipped emails to a file
    with open(SKIPPED_EMAILS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(skipped_emails))

    print(f"\n Skipped emails saved to '{SKIPPED_EMAILS_FILE}'.")
