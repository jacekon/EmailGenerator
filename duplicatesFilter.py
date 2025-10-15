# This script reads a text file containing email addresses separated by semicolons,
# removes duplicates, and saves the unique email addresses to a new file.
import re

def extract_emails(file_path):
    emails = set()
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            # Split emails by semicolon and clean spaces
            extracted_emails = [email.strip() for email in line.split(';') if email.strip()]
            emails.update(extracted_emails)
    return emails

def save_emails(emails, output_file):
    with open(output_file, 'w', encoding='utf-8') as file:
        for email in sorted(emails):
            file.write(email + '\n')

def main():
    input_file = "ux_campaign_email_addresses_3rd_batch.txt"
    output_file = "ux_campaign_email_addresses_3rd_batch_distinct.txt"
    unique_emails = extract_emails(input_file)
    save_emails(unique_emails, output_file)
    print(f"Processed {len(unique_emails)} unique emails. Saved to {output_file}.")

if __name__ == "__main__":
    main()
