#!/usr/bin/env python3
"""
Gmail Cleanup Script
Finds old and large emails in your Gmail account and offers deletion options.
"""

import os
import pickle
import base64
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.pickle.
# Using full Gmail access scope for permanent deletion capability
SCOPES = ['https://mail.google.com/']


def authenticate_gmail():
    """Authenticate and return Gmail API service."""
    creds = None
    
    # The file token.pickle stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    try:
        service = build('gmail', 'v1', credentials=creds)
        return service
    except HttpError as error:
        print(f'An error occurred: {error}')
        return None


def bytes_to_mb(bytes_size):
    """Convert bytes to megabytes."""
    return bytes_size / (1024 * 1024)


def get_email_details(service, msg_id):
    """Get detailed information about an email."""
    try:
        message = service.users().messages().get(
            userId='me', id=msg_id, format='full').execute()
        
        headers = message['payload']['headers']
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
        date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown')
        
        size = message.get('sizeEstimate', 0)
        
        return {
            'id': msg_id,
            'subject': subject,
            'from': sender,
            'date': date,
            'size': size,
            'size_mb': bytes_to_mb(size),
            'labels': message.get('labelIds', [])
        }
    except HttpError as error:
        print(f'An error occurred getting message {msg_id}: {error}')
        return None


def search_emails(service, query, max_results=100):
    """Search for emails matching the query."""
    try:
        results = service.users().messages().list(
            userId='me', q=query, maxResults=max_results).execute()
        
        messages = results.get('messages', [])
        
        if not messages:
            return []
        
        print(f"Found {len(messages)} emails matching criteria...")
        email_details = []
        
        for i, msg in enumerate(messages, 1):
            print(f"Processing email {i}/{len(messages)}...", end='\r')
            details = get_email_details(service, msg['id'])
            if details:
                email_details.append(details)
        
        print("\n")
        return email_details
        
    except HttpError as error:
        print(f'An error occurred during search: {error}')
        return []


def find_old_emails(service, days_old=365, max_results=100):
    """Find emails older than specified days."""
    date_threshold = datetime.now() - timedelta(days=days_old)
    date_str = date_threshold.strftime('%Y/%m/%d')
    
    query = f'before:{date_str}'
    print(f"\nSearching for emails older than {days_old} days (before {date_str})...")
    
    return search_emails(service, query, max_results)


def find_large_emails(service, min_size_mb=10, max_results=100):
    """Find emails larger than specified size in MB."""
    min_size_bytes = int(min_size_mb * 1024 * 1024)
    
    query = f'larger:{min_size_bytes}'
    print(f"\nSearching for emails larger than {min_size_mb} MB...")
    
    return search_emails(service, query, max_results)


def find_old_and_large_emails(service, days_old=365, min_size_mb=10, max_results=100):
    """Find emails that are both old AND large."""
    date_threshold = datetime.now() - timedelta(days=days_old)
    date_str = date_threshold.strftime('%Y/%m/%d')
    min_size_bytes = int(min_size_mb * 1024 * 1024)
    
    query = f'before:{date_str} larger:{min_size_bytes}'
    print(f"\nSearching for emails older than {days_old} days AND larger than {min_size_mb} MB...")
    
    return search_emails(service, query, max_results)


def parse_date(date_str):
    """Parse email date string to datetime object for sorting."""
    from email.utils import parsedate_to_datetime
    from datetime import timezone
    try:
        dt = parsedate_to_datetime(date_str)
        # Convert to UTC if timezone-aware, otherwise make it timezone-aware
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
        return dt
    except:
        # Return a timezone-aware minimum datetime
        return datetime.min.replace(tzinfo=timezone.utc)


def display_emails(emails, sort_by='date'):
    """Display email list in a formatted table."""
    if not emails:
        print("No emails found.")
        return
    
    # Sort emails
    if sort_by == 'size':
        emails.sort(key=lambda x: x['size'], reverse=True)
    elif sort_by == 'date':
        emails.sort(key=lambda x: parse_date(x['date']), reverse=False)  # Oldest first
    
    print(f"\n{'#':<4} {'Size (MB)':<12} {'Date':<32} {'From':<30} {'Subject':<50}")
    print("-" * 130)
    
    for i, email in enumerate(emails, 1):
        subject = email['subject'][:47] + '...' if len(email['subject']) > 50 else email['subject']
        sender = email['from'][:27] + '...' if len(email['from']) > 30 else email['from']
        date = email['date'][:29] + '...' if len(email['date']) > 32 else email['date']
        
        print(f"{i:<4} {email['size_mb']:<12.2f} {date:<32} {sender:<30} {subject:<50}")
    
    total_size = sum(e['size'] for e in emails)
    print("-" * 130)
    print(f"Total: {len(emails)} emails, {bytes_to_mb(total_size):.2f} MB")


def delete_emails(service, email_ids):
    """Delete multiple emails by their IDs."""
    if not email_ids:
        print("No emails to delete.")
        return
    
    print(f"\nDeleting {len(email_ids)} emails...")
    
    try:
        # Batch delete using trash (moves to trash, not permanent delete)
        service.users().messages().batchModify(
            userId='me',
            body={'ids': email_ids, 'addLabelIds': ['TRASH']}
        ).execute()
        
        print(f"Successfully moved {len(email_ids)} emails to trash.")
        print("Note: Emails are in trash and will be permanently deleted after 30 days.")
        
    except HttpError as error:
        print(f'An error occurred during deletion: {error}')


def permanent_delete_emails(service, email_ids):
    """Permanently delete emails (cannot be recovered)."""
    if not email_ids:
        print("No emails to delete.")
        return
    
    print(f"\n⚠️  WARNING: Permanently deleting {len(email_ids)} emails...")
    print("This action CANNOT be undone!")
    
    try:
        for i, email_id in enumerate(email_ids, 1):
            print(f"Deleting email {i}/{len(email_ids)}...", end='\r')
            service.users().messages().delete(userId='me', id=email_id).execute()
        
        print(f"\nSuccessfully deleted {len(email_ids)} emails permanently.")
        
    except HttpError as error:
        print(f'\nAn error occurred during deletion: {error}')


def main():
    """Main function to run the Gmail cleanup script."""
    print("=" * 50)
    print("Gmail Cleanup Tool")
    print("=" * 50)
    
    # Authenticate
    service = authenticate_gmail()
    if not service:
        print("Failed to authenticate. Exiting.")
        return
    
    print("\nAuthentication successful!")
    
    while True:
        print("\n" + "=" * 50)
        print("What would you like to do?")
        print("=" * 50)
        print("1. Find old emails (older than X days)")
        print("2. Find large emails (larger than X MB)")
        print("3. Find emails that are both old AND large")
        print("4. Exit")
        print("=" * 50)
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '4':
            print("\nGoodbye!")
            break
        
        emails = []
        
        if choice == '1':
            days = input("Enter minimum age in days (default 365): ").strip()
            days = int(days) if days.isdigit() else 365
            max_results = input("Maximum number of results (default 100): ").strip()
            max_results = int(max_results) if max_results.isdigit() else 100
            
            emails = find_old_emails(service, days, max_results)
            
        elif choice == '2':
            size = input("Enter minimum size in MB (default 10): ").strip()
            size = float(size) if size else 10
            max_results = input("Maximum number of results (default 100): ").strip()
            max_results = int(max_results) if max_results.isdigit() else 100
            
            emails = find_large_emails(service, size, max_results)
            
        elif choice == '3':
            days = input("Enter minimum age in days (default 365): ").strip()
            days = int(days) if days.isdigit() else 365
            size = input("Enter minimum size in MB (default 10): ").strip()
            size = float(size) if size else 10
            max_results = input("Maximum number of results (default 100): ").strip()
            max_results = int(max_results) if max_results.isdigit() else 100
            
            emails = find_old_and_large_emails(service, days, size, max_results)
        else:
            print("Invalid choice. Please try again.")
            continue
        
        if not emails:
            print("\nNo emails found matching your criteria.")
            continue
        
        # Display results (sorted by date - oldest first)
        display_emails(emails, sort_by='date')
        
        # Ask if user wants to delete
        print("\n" + "=" * 50)
        print("Select emails to move to trash:")
        print("=" * 50)
        print("Examples:")
        print("  • Single: 1")
        print("  • Multiple: 1,3,5")
        print("  • Range: 1-10")
        print("  • Combined: 1,3,5-10,15")
        print("  • All: all")
        print("  • None: (press Enter)")
        print("=" * 50)
        
        selection = input("\nEnter email numbers to move to trash: ").strip().lower()
        
        if not selection:
            print("No emails selected.")
            continue
        
        email_ids = []
        
        if selection == 'all':
            email_ids = [e['id'] for e in emails]
        else:
            for part in selection.split(','):
                part = part.strip()
                if '-' in part:
                    try:
                        start, end = part.split('-')
                        for i in range(int(start), int(end) + 1):
                            if 1 <= i <= len(emails):
                                email_ids.append(emails[i-1]['id'])
                    except ValueError:
                        print(f"Invalid range: {part}")
                elif part.isdigit():
                    i = int(part)
                    if 1 <= i <= len(emails):
                        email_ids.append(emails[i-1]['id'])
                    else:
                        print(f"Email number {i} is out of range (1-{len(emails)})")
                else:
                    print(f"Invalid input: {part}")
        
        if email_ids:
            # Remove duplicates while preserving order
            email_ids = list(dict.fromkeys(email_ids))
            
            print(f"\nSelected {len(email_ids)} email(s) to move to trash.")
            confirm = input("Confirm? (yes/no): ").strip().lower()
            
            if confirm == 'yes':
                delete_emails(service, email_ids)
            else:
                print("Deletion cancelled.")
        else:
            print("No valid emails selected.")


if __name__ == '__main__':
    main()
