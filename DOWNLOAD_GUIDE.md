# Download Feature Guide

## Overview

The Gmail Cleanup Tool now includes a **download feature** that allows you to save copies of emails and their attachments before deletion. This ensures you have a backup of important emails.

## How It Works

### Using the GUI Version

1. **Search for emails** using your criteria (old, large, or both)
2. **Select emails** by clicking the checkboxes next to them
3. **Click "💾 Download Selected"** button
4. **Choose a folder** where you want to save the emails
5. Wait for the download to complete

### What Gets Downloaded

For each email, a separate folder is created containing:

#### 1. Email Content Files
- **`email_content.txt`** - Plain text version of the email with headers
  - From, Date, Subject
  - Full email body in plain text
  
- **`email_content.html`** - HTML version (if available)
  - Formatted email with styling
  - Can be opened in any web browser

#### 2. Attachments
- All attachments are saved with their original filenames
- Supported file types: PDF, images, documents, archives, etc.
- Files are sanitized to prevent invalid characters

#### 3. Metadata File
- **`metadata.txt`** - Email information
  - Email ID
  - Sender
  - Date
  - Subject
  - Size
  - List of attachment filenames

## Folder Structure

Downloads are organized like this:

```
DownloadFolder/
├── 20251129_143022_Meeting_Notes/
│   ├── email_content.txt
│   ├── email_content.html
│   ├── metadata.txt
│   ├── Document.pdf
│   └── Image.jpg
├── 20251129_143025_Project_Report/
│   ├── email_content.txt
│   ├── metadata.txt
│   └── Report.xlsx
└── 20251129_143028_Invoice/
    ├── email_content.txt
    ├── email_content.html
    ├── metadata.txt
    └── Invoice_12345.pdf
```

Each folder is named: `YYYYMMDD_HHMMSS_EmailSubject`

## Example: email_content.txt

```
From: sender@example.com
Date: Fri, 29 Nov 2024 14:30:22 +0000
Subject: Meeting Notes
Email ID: 18b2f3d4e5a6b7c8

======================================================================

Hi Team,

Here are the notes from today's meeting...

[Full email body content]
```

## Example: metadata.txt

```
Email ID: 18b2f3d4e5a6b7c8
From: sender@example.com
Date: Fri, 29 Nov 2024 14:30:22 +0000
Subject: Meeting Notes
Size: 2547891 bytes
Attachments: 2

Attachment Files:
  - Meeting_Notes.pdf
  - Presentation.pptx
```

## Use Cases

### 1. Backup Before Deletion
Download important emails before permanently deleting them:
1. Search for old emails (e.g., 2+ years)
2. Select emails you want to archive
3. Download them to an external drive
4. Delete from Gmail to free up space

### 2. Archive Large Attachments
Save large files locally and delete from Gmail:
1. Search for emails > 10 MB
2. Download emails with attachments
3. Move to trash to recover storage quota

### 3. Compliance & Record Keeping
Keep records of important correspondence:
1. Download business emails
2. Store in organized folders
3. Keep offline backups

## Tips

✅ **DO:**
- Choose a dedicated folder for downloads
- Review downloads before deleting emails
- Keep backups on external storage
- Download in smaller batches (10-50 emails)

⚠️ **DON'T:**
- Download to system folders (like Desktop)
- Download hundreds of emails at once (may be slow)
- Delete the Gmail API token while downloading

## Troubleshooting

### "Download failed" error
- Check your internet connection
- Ensure you have write permissions to the folder
- Try downloading fewer emails at a time

### Missing attachments
- Some emails may not have downloadable attachments
- Check if Gmail blocks certain file types
- Verify the email actually has attachments in Gmail

### Encoding issues in text files
- Most emails use UTF-8 encoding
- Open with a text editor that supports UTF-8
- HTML files should display correctly in browsers

## Performance

- **Small emails** (no attachments): ~1 second per email
- **Large emails** (with attachments): ~3-10 seconds per email
- **Progress indicator**: Shows current download status
- **Threading**: Downloads run in background, UI stays responsive

## Security Notes

🔒 Downloaded files contain:
- Full email content
- Sender information
- Attachments (potentially sensitive)

**Keep downloads secure:**
- Store in encrypted folders
- Don't share download folders
- Delete local copies when no longer needed
- Use secure backup solutions

## Next Steps

After downloading:
1. ✅ Verify all files are saved correctly
2. ✅ Check attachments can be opened
3. ✅ Move to permanent backup location
4. ✅ Proceed with deletion in Gmail

---

**Ready to backup your emails!** 💾✨
