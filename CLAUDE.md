# EmailGenerator

A set of Python scripts for running personalized email outreach campaigns. The typical workflow is: extract addresses from `.eml` files → deduplicate → filter out previously contacted addresses → generate personalized `.emltpl` files → open them in batches in Outlook.

## Scripts

| Script | Purpose |
|---|---|
| `00extractEmailAddresses-optional.py` | Parses a directory of `.eml` files and extracts all addresses from headers (and optionally body). Outputs one address per line. Takes `input_dir` (default: `eml-input-folder`) and `output_file` (default: `00emails.txt`) as positional args; supports `--include-body`, `--recursive`, `--no-sort`, `--keep-duplicates`. |
| `01deduplicateEmails.py` | Reads a semicolon-separated or one-per-line email file, deduplicates, writes `<input>-distinct.txt`. Args: `input_file` (default: `00emails.txt`), `output_file` (default: `01emails-distinct.txt`). |
| `02filterEmailsFromPreviousCampaign-optional.py` | Subtracts addresses in exclusion files from a target list. Args: `input_file` (default: `01emails-distinct.txt`), then optional exclusion files (default: all `*.txt` in `emails-used-in-previous-campaigns/`). Writes `02emails-distinct-filtered.txt` (or `<input>-filtered.txt` for custom input). |
| `03genEmailsFromTmpl.py` | Reads a filtered address list and a `.emltpl` template, personalizes with `{name}` / `{lastname}` / `{emailaddress}`, writes per-recipient `.emltpl` files to `output_emails/`. Handles any number of name segments and hyphenated names (`jacek-placek.patelnia@piec.com` → `Jacek-Placek`). Unrecognised formats go to `skipped_emails.txt`. Args: `emails_file` (default: `02emails-distinct-filtered.txt`), `template_file` (default: `Campaign-email-template.emltpl`), `output_dir` (default: `output_emails`). |
| `04openFiles.py` | Opens batches of `.emltpl` files in Microsoft Outlook, tracking progress in `04progress-of-opened.txt` so reruns continue from where they left off. Args: `output_dir` (default: `output_emails`), `batch_size` (default: `33`). |

## Key files (not in repo, generated at runtime)

- `00emails.txt` — input email addresses (semicolon-separated or one per line)
- `01emails-distinct.txt` — deduplicated output of `01deduplicateEmails.py`
- `02emails-distinct-filtered.txt` — filtered output of `02filterEmailsFromPreviousCampaign-optional.py`
- `output_emails/` — personalized `.emltpl` files, one per recipient
- `skipped_emails.txt` — addresses that didn't match a recognised format and were skipped

## Tracked files and folders (committed to repo)

- `04progress-of-opened.txt` — integer offset tracking how many templates have been opened in Outlook
- `eml-input-folder/` — drop `.eml` files here before running step 00
- `emails-used-in-previous-campaigns/` — drop here `.txt` with lists from previous campaigns before running step 02
- `output_emails/` — created at repo init; contents are git-ignored
- `Campaign-email-template.emltpl` — the email template used by step 03

## Campaign context

The campaign is a research survey. Addresses are sourced from existing `.eml` mailboxes (inboxes, sent folders, etc.). The template file is `Campaign-email-template.emltpl`.

## No tests, no dependencies

Pure stdlib Python 3.10+. No `requirements.txt`. No test suite. Scripts are standalone and run directly with `python <script>.py`.
