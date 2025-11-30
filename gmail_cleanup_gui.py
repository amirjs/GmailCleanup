#!/usr/bin/env python3
"""
Gmail Cleanup Script - GUI Version
Interactive grid view with checkboxes to select and delete emails.
"""

import os
import pickle
import base64
import re
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from datetime import datetime, timedelta, timezone
from threading import Thread
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from email.utils import parsedate_to_datetime

# If modifying these scopes, delete the file token.pickle.
# Using full Gmail access scope for permanent deletion capability
SCOPES = ['https://mail.google.com/']


def bytes_to_mb(bytes_size):
    """Convert bytes to megabytes."""
    return bytes_size / (1024 * 1024)


def parse_date(date_str):
    """Parse email date string to datetime object for sorting."""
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


def format_date(date_str):
    """Format date string to readable format."""
    try:
        dt = parsedate_to_datetime(date_str)
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return date_str[:16] if len(date_str) > 16 else date_str


def sanitize_filename(filename, max_length=100):
    """
    Sanitize filename to be safe for all filesystems.
    Handles Unicode characters (Chinese, Arabic, etc.) properly.
    """
    import unicodedata
    
    # First, normalize Unicode characters
    filename = unicodedata.normalize('NFKD', filename)
    
    # Replace Windows/filesystem illegal characters
    illegal_chars = r'[<>:"/\\|?*\x00-\x1f]'
    filename = re.sub(illegal_chars, '_', filename)
    
    # Remove leading/trailing spaces and dots (problematic on Windows)
    filename = filename.strip(). strip('.')
    
    # If filename is empty after sanitization, use a default
    if not filename:
        filename = "unnamed"
    
    # Limit length
    if len(filename) > max_length:
        # Try to preserve file extension
        parts = filename.rsplit('.', 1)
        if len(parts) == 2 and len(parts[1]) <= 10:
            # Has extension
            name, ext = parts
            filename = name[:max_length-len(ext)-1] + '.' + ext
        else:
            filename = filename[:max_length]
    
    return filename


class GmailCleanupGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gmail Cleanup Tool")
        self.root.geometry("1400x800")
        
        self.service = None
        self.emails = []
        self.selected_emails = set()
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        self.setup_ui()
        
        # Authenticate on startup
        self.authenticate()
    
    def setup_ui(self):
        """Setup the user interface."""
        
        # Top frame - Search controls
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)
        
        # Search type
        ttk.Label(top_frame, text="Search Type:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.search_type = tk.StringVar(value="old")
        search_frame = ttk.Frame(top_frame)
        search_frame.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        ttk.Radiobutton(search_frame, text="Old Emails", variable=self.search_type, 
                       value="old").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(search_frame, text="Large Emails", variable=self.search_type, 
                       value="large").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(search_frame, text="Old & Large", variable=self.search_type, 
                       value="both").pack(side=tk.LEFT, padx=5)
        
        # Days old
        ttk.Label(top_frame, text="Min Age (days):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.days_entry = ttk.Entry(top_frame, width=10)
        self.days_entry.insert(0, "365")
        self.days_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Size MB
        ttk.Label(top_frame, text="Min Size (MB):").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.size_entry = ttk.Entry(top_frame, width=10)
        self.size_entry.insert(0, "10")
        self.size_entry.grid(row=1, column=3, sticky=tk.W, padx=5, pady=5)
        
        # Max results
        ttk.Label(top_frame, text="Max Results:").grid(row=1, column=4, sticky=tk.W, padx=5, pady=5)
        self.max_entry = ttk.Entry(top_frame, width=10)
        self.max_entry.insert(0, "100")
        self.max_entry.grid(row=1, column=5, sticky=tk.W, padx=5, pady=5)
        
        # Search button
        self.search_btn = ttk.Button(top_frame, text="🔍 Search", command=self.search_emails)
        self.search_btn.grid(row=1, column=6, padx=10, pady=5)
        
        # Status label
        self.status_label = ttk.Label(top_frame, text="Ready", foreground="green")
        self.status_label.grid(row=0, column=2, columnspan=3, sticky=tk.W, padx=5)
        
        # Middle frame - Email grid
        middle_frame = ttk.Frame(self.root, padding="10")
        middle_frame.pack(fill=tk.BOTH, expand=True)
        
        # Selection controls
        select_frame = ttk.Frame(middle_frame)
        select_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(select_frame, text="Select All", command=self.select_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(select_frame, text="Deselect All", command=self.deselect_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(select_frame, text="Invert Selection", command=self.invert_selection).pack(side=tk.LEFT, padx=5)
        
        self.selection_label = ttk.Label(select_frame, text="Selected: 0 emails (0.00 MB)")
        self.selection_label.pack(side=tk.LEFT, padx=20)
        
        # Treeview with checkboxes
        tree_frame = ttk.Frame(middle_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        # Treeview
        self.tree = ttk.Treeview(tree_frame, 
                                 columns=("select", "date", "size", "from", "subject"),
                                 show="headings",
                                 yscrollcommand=vsb.set,
                                 xscrollcommand=hsb.set,
                                 selectmode="extended")
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        # Configure columns
        self.tree.heading("select", text="☐", command=lambda: self.toggle_all())
        self.tree.heading("date", text="Date", command=lambda: self.sort_by("date"))
        self.tree.heading("size", text="Size (MB)", command=lambda: self.sort_by("size"))
        self.tree.heading("from", text="From", command=lambda: self.sort_by("from"))
        self.tree.heading("subject", text="Subject", command=lambda: self.sort_by("subject"))
        
        self.tree.column("select", width=40, anchor=tk.CENTER, stretch=False)
        self.tree.column("date", width=150, anchor=tk.W)
        self.tree.column("size", width=100, anchor=tk.E)
        self.tree.column("from", width=250, anchor=tk.W)
        self.tree.column("subject", width=500, anchor=tk.W)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind click event
        self.tree.bind("<Button-1>", self.on_tree_click)
        self.tree.bind("<space>", self.on_space_press)
        
        # Bottom frame - Action buttons
        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.pack(fill=tk.X)
        
        ttk.Button(bottom_frame, text="📎 Attachments Only", 
                  command=self.download_attachments_only, style="Success.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="💾 Email + Attachments", 
                  command=self.download_emails_and_attachments, style="Success.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="🗑️ Move to Trash", 
                  command=self.move_to_trash, style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="⚠️ Permanent Delete", 
                  command=self.permanent_delete, style="Danger.TButton").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="🔄 Refresh", 
                  command=self.refresh).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(bottom_frame, text="❌ Exit", 
                  command=self.root.quit).pack(side=tk.RIGHT, padx=5)
        
        # Configure button styles
        style = ttk.Style()
        style.configure("Success.TButton", foreground="green")
        style.configure("Accent.TButton", foreground="blue")
        style.configure("Danger.TButton", foreground="red")
    
    def authenticate(self):
        """Authenticate with Gmail API."""
        self.status_label.config(text="Authenticating...", foreground="orange")
        self.root.update()
        
        def auth_thread():
            creds = None
            
            if os.path.exists('token.pickle'):
                with open('token.pickle', 'rb') as token:
                    creds = pickle.load(token)
            
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'credentials.json', SCOPES)
                    creds = flow.run_local_server(port=0)
                
                with open('token.pickle', 'wb') as token:
                    pickle.dump(creds, token)
            
            try:
                self.service = build('gmail', 'v1', credentials=creds)
                self.status_label.config(text="✓ Authenticated - Ready to search", foreground="green")
            except HttpError as error:
                self.status_label.config(text=f"Authentication failed: {error}", foreground="red")
        
        Thread(target=auth_thread, daemon=True).start()
    
    def search_emails(self):
        """Search for emails based on criteria."""
        if not self.service:
            messagebox.showerror("Error", "Not authenticated. Please wait for authentication to complete.")
            return
        
        search_type = self.search_type.get()
        
        try:
            days = int(self.days_entry.get())
            size_mb = float(self.size_entry.get())
            max_results = int(self.max_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for search criteria.")
            return
        
        self.status_label.config(text="Searching...", foreground="orange")
        self.search_btn.config(state="disabled")
        self.root.update()
        
        def search_thread():
            try:
                # Build query
                date_threshold = datetime.now() - timedelta(days=days)
                date_str = date_threshold.strftime('%Y/%m/%d')
                min_size_bytes = int(size_mb * 1024 * 1024)
                
                if search_type == "old":
                    query = f'before:{date_str}'
                elif search_type == "large":
                    query = f'larger:{min_size_bytes}'
                else:  # both
                    query = f'before:{date_str} larger:{min_size_bytes}'
                
                # Search emails
                results = self.service.users().messages().list(
                    userId='me', q=query, maxResults=max_results).execute()
                
                messages = results.get('messages', [])
                
                if not messages:
                    self.status_label.config(text="No emails found", foreground="blue")
                    self.search_btn.config(state="normal")
                    return
                
                self.emails = []
                total = len(messages)
                
                for i, msg in enumerate(messages, 1):
                    self.status_label.config(text=f"Processing {i}/{total}...", foreground="orange")
                    self.root.update()
                    
                    details = self.get_email_details(msg['id'])
                    if details:
                        self.emails.append(details)
                
                # Sort by date (oldest first)
                self.emails.sort(key=lambda x: parse_date(x['date']))
                
                # Update tree
                self.update_tree()
                
                total_size = sum(e['size'] for e in self.emails)
                self.status_label.config(
                    text=f"✓ Found {len(self.emails)} emails ({bytes_to_mb(total_size):.2f} MB)",
                    foreground="green")
                
            except HttpError as error:
                self.status_label.config(text=f"Search failed: {error}", foreground="red")
            finally:
                self.search_btn.config(state="normal")
        
        Thread(target=search_thread, daemon=True).start()
    
    def get_email_details(self, msg_id):
        """Get detailed information about an email."""
        try:
            message = self.service.users().messages().get(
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
                'size_mb': bytes_to_mb(size)
            }
        except HttpError:
            return None
    
    def update_tree(self):
        """Update treeview with current emails."""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Clear selections
        self.selected_emails.clear()
        
        # Add emails
        for email in self.emails:
            self.tree.insert("", tk.END, iid=email['id'], values=(
                "☐",
                format_date(email['date']),
                f"{email['size_mb']:.2f}",
                email['from'][:50],
                email['subject'][:100]
            ))
        
        self.update_selection_label()
    
    def on_tree_click(self, event):
        """Handle tree click events."""
        region = self.tree.identify("region", event.x, event.y)
        
        if region == "cell":
            column = self.tree.identify_column(event.x)
            item = self.tree.identify_row(event.y)
            
            if column == "#1" and item:  # Select column
                self.toggle_selection(item)
    
    def on_space_press(self, event):
        """Handle space bar press to toggle selection."""
        selection = self.tree.selection()
        for item in selection:
            self.toggle_selection(item)
    
    def toggle_selection(self, item_id):
        """Toggle email selection."""
        if item_id in self.selected_emails:
            self.selected_emails.remove(item_id)
            values = list(self.tree.item(item_id, "values"))
            values[0] = "☐"
            self.tree.item(item_id, values=values)
        else:
            self.selected_emails.add(item_id)
            values = list(self.tree.item(item_id, "values"))
            values[0] = "☑"
            self.tree.item(item_id, values=values)
        
        self.update_selection_label()
    
    def select_all(self):
        """Select all emails."""
        for item in self.tree.get_children():
            if item not in self.selected_emails:
                self.selected_emails.add(item)
                values = list(self.tree.item(item, "values"))
                values[0] = "☑"
                self.tree.item(item, values=values)
        self.update_selection_label()
    
    def deselect_all(self):
        """Deselect all emails."""
        for item in self.selected_emails.copy():
            self.selected_emails.remove(item)
            values = list(self.tree.item(item, "values"))
            values[0] = "☐"
            self.tree.item(item, values=values)
        self.update_selection_label()
    
    def invert_selection(self):
        """Invert current selection."""
        for item in self.tree.get_children():
            self.toggle_selection(item)
    
    def toggle_all(self):
        """Toggle all selections."""
        if len(self.selected_emails) == len(self.emails):
            self.deselect_all()
        else:
            self.select_all()
    
    def update_selection_label(self):
        """Update the selection count label."""
        count = len(self.selected_emails)
        total_size = sum(e['size'] for e in self.emails if e['id'] in self.selected_emails)
        self.selection_label.config(
            text=f"Selected: {count} emails ({bytes_to_mb(total_size):.2f} MB)"
        )
    
    def sort_by(self, column):
        """Sort emails by column."""
        if not self.emails:
            return
        
        if column == "date":
            self.emails.sort(key=lambda x: parse_date(x['date']))
        elif column == "size":
            self.emails.sort(key=lambda x: x['size'], reverse=True)
        elif column == "from":
            self.emails.sort(key=lambda x: x['from'].lower())
        elif column == "subject":
            self.emails.sort(key=lambda x: x['subject'].lower())
        
        self.update_tree_preserve_selection()
    
    def update_tree_preserve_selection(self):
        """Update tree while preserving selections."""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add emails with preserved selection state
        for email in self.emails:
            checkbox = "☑" if email['id'] in self.selected_emails else "☐"
            self.tree.insert("", tk.END, iid=email['id'], values=(
                checkbox,
                format_date(email['date']),
                f"{email['size_mb']:.2f}",
                email['from'][:50],
                email['subject'][:100]
            ))
    
    def download_attachments_only(self):
        """Download only attachments from selected emails."""
        if not self.selected_emails:
            messagebox.showwarning("No Selection", "Please select emails to download attachments from.")
            return
        
        # Ask user to select download directory
        download_dir = filedialog.askdirectory(title="Select folder to save attachments")
        if not download_dir:
            return
        
        count = len(self.selected_emails)
        self.status_label.config(text=f"Downloading attachments from {count} emails...", foreground="orange")
        self.root.update()
        
        def download_thread():
            try:
                total_attachments = 0
                emails_with_attachments = 0
                
                for i, email_id in enumerate(self.selected_emails, 1):
                    self.status_label.config(text=f"Processing {i}/{count}...", foreground="orange")
                    self.root.update()
                    
                    # Get full email details
                    message = self.service.users().messages().get(
                        userId='me', id=email_id, format='full').execute()
                    
                    # Extract email metadata for folder name
                    headers = message['payload']['headers']
                    subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                    
                    # Create safe filename - properly handles Unicode (Chinese, Arabic, etc.)
                    safe_subject = sanitize_filename(subject, max_length=100)
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                    email_folder = os.path.join(download_dir, f"{timestamp}_{safe_subject}")
                    
                    # Download attachments
                    attachments = self.download_attachments(message, email_folder)
                    
                    if attachments:
                        emails_with_attachments += 1
                        total_attachments += len(attachments)
                        
                        # Save a simple info file
                        info_file = os.path.join(email_folder, "_info.txt")
                        with open(info_file, 'w', encoding='utf-8') as f:
                            f.write(f"Email ID: {email_id}\n")
                            f.write(f"Subject: {subject}\n")
                            f.write(f"Attachments: {len(attachments)}\n\n")
                            for att in attachments:
                                f.write(f"  - {att}\n")
                
                self.status_label.config(
                    text=f"✓ Downloaded {total_attachments} attachments from {emails_with_attachments} emails",
                    foreground="green")
                messagebox.showinfo("Success", 
                                  f"Downloaded {total_attachments} attachment(s) from {emails_with_attachments} email(s)\n\n"
                                  f"Saved to: {download_dir}")
                
            except Exception as error:
                self.status_label.config(text=f"Download failed: {error}", foreground="red")
                messagebox.showerror("Error", f"Failed to download attachments: {error}")
        
        Thread(target=download_thread, daemon=True).start()
    
    def download_emails_and_attachments(self):
        """Download selected emails with full content and attachments."""
        if not self.selected_emails:
            messagebox.showwarning("No Selection", "Please select emails to download.")
            return
        
        # Ask user to select download directory
        download_dir = filedialog.askdirectory(title="Select folder to save emails and attachments")
        if not download_dir:
            return
        
        count = len(self.selected_emails)
        self.status_label.config(text=f"Downloading {count} emails...", foreground="orange")
        self.root.update()
        
        def download_thread():
            try:
                downloaded = 0
                total_attachments = 0
                
                for i, email_id in enumerate(self.selected_emails, 1):
                    self.status_label.config(text=f"Downloading {i}/{count}...", foreground="orange")
                    self.root.update()
                    
                    # Get full email details
                    message = self.service.users().messages().get(
                        userId='me', id=email_id, format='full').execute()
                    
                    # Extract email metadata
                    headers = message['payload']['headers']
                    subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                    sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                    date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown')
                    
                    # Create safe filename - properly handles Unicode (Chinese, Arabic, etc.)
                    safe_subject = sanitize_filename(subject, max_length=100)
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                    email_folder = os.path.join(download_dir, f"{timestamp}_{safe_subject}")
                    os.makedirs(email_folder, exist_ok=True)
                    
                    # Save email content as text
                    email_content = self.extract_email_body(message)
                    email_file = os.path.join(email_folder, "email_content.txt")
                    with open(email_file, 'w', encoding='utf-8') as f:
                        f.write(f"From: {sender}\n")
                        f.write(f"Date: {date}\n")
                        f.write(f"Subject: {subject}\n")
                        f.write(f"Email ID: {email_id}\n")
                        f.write("\n" + "="*70 + "\n\n")
                        f.write(email_content)
                    
                    # Save email as HTML if available
                    html_content = self.extract_email_html(message)
                    if html_content:
                        html_file = os.path.join(email_folder, "email_content.html")
                        with open(html_file, 'w', encoding='utf-8') as f:
                            f.write(html_content)
                    
                    # Download attachments
                    attachments = self.download_attachments(message, email_folder)
                    total_attachments += len(attachments)
                    
                    # Save metadata
                    metadata_file = os.path.join(email_folder, "metadata.txt")
                    with open(metadata_file, 'w', encoding='utf-8') as f:
                        f.write(f"Email ID: {email_id}\n")
                        f.write(f"From: {sender}\n")
                        f.write(f"Date: {date}\n")
                        f.write(f"Subject: {subject}\n")
                        f.write(f"Size: {message.get('sizeEstimate', 0)} bytes\n")
                        f.write(f"Attachments: {len(attachments)}\n")
                        if attachments:
                            f.write("\nAttachment Files:\n")
                            for att in attachments:
                                f.write(f"  - {att}\n")
                    
                    downloaded += 1
                
                self.status_label.config(
                    text=f"✓ Downloaded {downloaded} emails with {total_attachments} attachments",
                    foreground="green")
                messagebox.showinfo("Success", 
                                  f"Downloaded {downloaded} email(s) with {total_attachments} attachment(s)\n\n"
                                  f"Saved to: {download_dir}")
                
            except Exception as error:
                self.status_label.config(text=f"Download failed: {error}", foreground="red")
                messagebox.showerror("Error", f"Failed to download emails: {error}")
        
        Thread(target=download_thread, daemon=True).start()
    
    def extract_email_body(self, message):
        """Extract plain text body from email."""
        try:
            if 'parts' in message['payload']:
                parts = message['payload']['parts']
                for part in parts:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    elif part['mimeType'] == 'multipart/alternative' and 'parts' in part:
                        for subpart in part['parts']:
                            if subpart['mimeType'] == 'text/plain' and 'data' in subpart['body']:
                                return base64.urlsafe_b64decode(subpart['body']['data']).decode('utf-8')
            
            # If no parts, try getting data directly
            if 'body' in message['payload'] and 'data' in message['payload']['body']:
                return base64.urlsafe_b64decode(message['payload']['body']['data']).decode('utf-8')
            
            return "No text content found"
        except Exception as e:
            return f"Error extracting email body: {e}"
    
    def extract_email_html(self, message):
        """Extract HTML body from email."""
        try:
            if 'parts' in message['payload']:
                parts = message['payload']['parts']
                for part in parts:
                    if part['mimeType'] == 'text/html':
                        if 'data' in part['body']:
                            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    elif part['mimeType'] == 'multipart/alternative' and 'parts' in part:
                        for subpart in part['parts']:
                            if subpart['mimeType'] == 'text/html' and 'data' in subpart['body']:
                                return base64.urlsafe_b64decode(subpart['body']['data']).decode('utf-8')
            return None
        except:
            return None
    
    def download_attachments(self, message, folder):
        """Download all attachments from an email."""
        attachments = []
        
        try:
            # Create folder only if there are attachments
            has_attachments = False
            
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part.get('filename'):
                        has_attachments = True
                        break
            
            if not has_attachments:
                return attachments
            
            # Create folder now
            os.makedirs(folder, exist_ok=True)
            
            # Download attachments
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part.get('filename'):
                        attachment = self.get_attachment(message['id'], part)
                        if attachment:
                            filename = part['filename']
                            # Sanitize filename - properly handles Unicode characters
                            filename = sanitize_filename(filename, max_length=200)
                            filepath = os.path.join(folder, filename)
                            
                            with open(filepath, 'wb') as f:
                                f.write(attachment)
                            
                            attachments.append(filename)
        except Exception as e:
            print(f"Error downloading attachments: {e}")
        
        return attachments
    
    def get_attachment(self, msg_id, part):
        """Get attachment data from email part."""
        try:
            if 'data' in part['body']:
                data = part['body']['data']
            else:
                att_id = part['body']['attachmentId']
                att = self.service.users().messages().attachments().get(
                    userId='me', messageId=msg_id, id=att_id).execute()
                data = att['data']
            
            return base64.urlsafe_b64decode(data)
        except Exception as e:
            print(f"Error getting attachment: {e}")
            return None
    
    def move_to_trash(self):
        """Move selected emails to trash."""
        if not self.selected_emails:
            messagebox.showwarning("No Selection", "Please select emails to move to trash.")
            return
        
        count = len(self.selected_emails)
        if not messagebox.askyesno("Confirm", 
                                   f"Move {count} email(s) to trash?\n\n"
                                   "They will be recoverable for 30 days."):
            return
        
        self.status_label.config(text=f"Moving {count} emails to trash...", foreground="orange")
        self.root.update()
        
        def delete_thread():
            try:
                self.service.users().messages().batchModify(
                    userId='me',
                    body={'ids': list(self.selected_emails), 'addLabelIds': ['TRASH']}
                ).execute()
                
                # Remove from display
                for email_id in self.selected_emails:
                    self.emails = [e for e in self.emails if e['id'] != email_id]
                
                self.selected_emails.clear()
                self.update_tree()
                
                self.status_label.config(text=f"✓ Moved {count} emails to trash", foreground="green")
                messagebox.showinfo("Success", f"Moved {count} email(s) to trash.")
                
            except HttpError as error:
                self.status_label.config(text=f"Delete failed: {error}", foreground="red")
                messagebox.showerror("Error", f"Failed to move emails: {error}")
        
        Thread(target=delete_thread, daemon=True).start()
    
    def permanent_delete(self):
        """Permanently delete selected emails."""
        if not self.selected_emails:
            messagebox.showwarning("No Selection", "Please select emails to delete.")
            return
        
        count = len(self.selected_emails)
        if not messagebox.askyesno("⚠️ PERMANENT DELETE WARNING ⚠️",
                                   f"PERMANENTLY delete {count} email(s)?\n\n"
                                   "⚠️ THIS CANNOT BE UNDONE! ⚠️\n\n"
                                   "Are you absolutely sure?",
                                   icon='warning'):
            return
        
        self.status_label.config(text=f"Permanently deleting {count} emails...", foreground="red")
        self.root.update()
        
        def delete_thread():
            try:
                for i, email_id in enumerate(self.selected_emails, 1):
                    self.status_label.config(text=f"Deleting {i}/{count}...", foreground="red")
                    self.root.update()
                    self.service.users().messages().delete(userId='me', id=email_id).execute()
                
                # Remove from display
                for email_id in self.selected_emails:
                    self.emails = [e for e in self.emails if e['id'] != email_id]
                
                self.selected_emails.clear()
                self.update_tree()
                
                self.status_label.config(text=f"✓ Permanently deleted {count} emails", foreground="green")
                messagebox.showinfo("Success", f"Permanently deleted {count} email(s).")
                
            except HttpError as error:
                self.status_label.config(text=f"Delete failed: {error}", foreground="red")
                messagebox.showerror("Error", f"Failed to delete emails: {error}")
        
        Thread(target=delete_thread, daemon=True).start()
    
    def refresh(self):
        """Refresh the email list."""
        self.search_emails()


def main():
    root = tk.Tk()
    app = GmailCleanupGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
