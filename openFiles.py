#this script opens a batch of email templates in Outlook and tracks progress
# so that the next time it runs, it continues from where it left off.
import os
import subprocess

# File paths
OUTPUT_DIR = "ux_output_emails"
PROGRESS_FILE = "ux_progress.txt"
BATCH_SIZE = 33  # Number of emails to open at a time

# Get the list of all email templates
all_templates = sorted([f for f in os.listdir(OUTPUT_DIR) if f.endswith(".emltpl")])

# Read progress
if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        last_processed = int(f.read().strip())
else:
    last_processed = 0

# Get the next batch
next_batch = all_templates[last_processed:last_processed + BATCH_SIZE]

if not next_batch:
    print("All email templates have already been processed!")
    exit()

# Open the batch in Outlook
for template in next_batch:
    template_path = os.path.join(OUTPUT_DIR, template)
    try:
        subprocess.run(["open", "-a", "Microsoft Outlook", template_path])
        print(f"Opened: {template}")
    except Exception as e:
        print(f"Error opening {template}: {e}")

# Update progress
new_progress = last_processed + len(next_batch)
with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
    f.write(str(new_progress))

print(f"Processed {len(next_batch)} emails. Next batch will start from {new_progress}.")
