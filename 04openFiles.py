"""
Opens a batch of .emltpl files in Microsoft Outlook, tracking progress so
reruns continue from where they left off.

Usage:
    python 04openFiles.py [output_dir] [batch_size]

Arguments:
    output_dir   Directory containing .emltpl files (default: output_emails)
    batch_size   Number of files to open per run (default: 33)

Example:
    python 04openFiles.py
    python 04openFiles.py output_emails 20
"""
import os
import sys
import subprocess

DEFAULT_OUTPUT_DIR = "output_emails"
DEFAULT_BATCH_SIZE = 33
PROGRESS_FILE = "04progress-of-opened.txt"

OUTPUT_DIR = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUTPUT_DIR
BATCH_SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_BATCH_SIZE

all_templates = sorted([f for f in os.listdir(OUTPUT_DIR) if f.endswith(".emltpl")])

if os.path.exists(PROGRESS_FILE):
    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        last_processed = int(f.read().strip())
else:
    last_processed = 0

next_batch = all_templates[last_processed:last_processed + BATCH_SIZE]

if not next_batch:
    print("All email templates have already been processed!")
    exit()

for template in next_batch:
    template_path = os.path.join(OUTPUT_DIR, template)
    try:
        subprocess.run(["open", "-a", "Microsoft Outlook", template_path])
        print(f"Opened: {template}")
    except Exception as e:
        print(f"Error opening {template}: {e}")

new_progress = last_processed + len(next_batch)
with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
    f.write(str(new_progress))

print(f"Processed {len(next_batch)} emails. Next batch will start from {new_progress}.")
