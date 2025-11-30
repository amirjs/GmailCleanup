# Gmail Cleanup Tool

A powerful Python application to help you manage your Gmail inbox by finding and deleting old and large emails. Features both a command-line interface and a modern GUI with download capabilities.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)

## ✨ Features

- 🔍 **Smart Search** - Find emails by age, size, or both
- 🖥️ **Modern GUI** - Interactive grid view with sortable columns and checkboxes
- 📥 **Download Emails** - Backup emails and attachments before deletion (supports all languages including Chinese, Arabic, Japanese)
- 🗑️ **Safe Deletion** - Move to trash (recoverable for 30 days) or permanent delete
- 🎯 **Selective Actions** - Choose individual emails via checkboxes
- 🌍 **Unicode Support** - Full support for international languages in filenames
- ⌨️ **CLI Available** - Command-line version for automation

## 📸 Screenshots

### GUI Version
- Interactive grid with email preview
- Dual download options (attachments only or full email)
- Real-time selection counter with total size
- Progress indicators for all operations

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- A Google account with Gmail
- Google Cloud project with Gmail API enabled

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/gmail-cleanup.git
cd gmail-cleanup
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up Google Cloud credentials**

   See [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions on:
   - Creating a Google Cloud project
   - Enabling the Gmail API
   - Setting up OAuth 2.0 credentials
   - Configuring the OAuth consent screen

4. **Download your credentials**
   - Download `credentials.json` from Google Cloud Console
   - Place it in the project root directory
   - **Never commit this file!** (it's in `.gitignore`)

5. **Run the application**
```bash
# GUI version (recommended)
python gmail_cleanup_gui.py

# CLI version
python gmail_cleanup.py
```

On first run, you'll be prompted to authenticate via your browser.

## Usage

### GUI Version (Recommended)

```bash
python gmail_cleanup_gui.py
```

**Features:**
- ✅ Interactive grid view with sortable columns
- ✅ Checkbox selection for individual emails
- ✅ Two download options:
  - 📎 **Attachments Only** - Downloads just the attachment files
  - 💾 **Email + Attachments** - Downloads full email content, HTML, metadata, and attachments
- ✅ Visual progress indicators
- ✅ Select All / Deselect All / Invert Selection
- ✅ Real-time selection counter showing total size

**How to use:**
1. Choose search criteria (old emails, large emails, or both)
2. Click **🔍 Search** button
3. Select emails using checkboxes
4. **Optional:** Download emails before deletion:
   - Click **📎 Attachments Only** to download just attachment files
   - Click **💾 Email + Attachments** to download complete email backup
5. Click **🗑️ Move Selected to Trash** or **⚠️ Permanent Delete**

See [DOWNLOAD_GUIDE.md](DOWNLOAD_GUIDE.md) for details on download features.

### Command-Line Version

```bash
python gmail_cleanup.py
```

Perfect for automation and scripting.

### First Run - Authentication

On the first run:
1. Browser opens automatically
2. Log in to your Google account
3. Grant permissions to the app
4. Authentication tokens saved in `token.pickle`

**Note:** If you see "Access blocked" error, make sure your email is added as a test user in Google Cloud Console OAuth consent screen. See [SETUP_GUIDE.md](SETUP_GUIDE.md) for details.

## 📚 Documentation

- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Complete setup instructions for Google Cloud Console
- [DOWNLOAD_GUIDE.md](DOWNLOAD_GUIDE.md) - Guide to download features and folder structure
- [UNICODE_FIX.md](UNICODE_FIX.md) - Technical details on international language support
- [CONTRIBUTING.md](CONTRIBUTING.md) - How to contribute to this project

## 💡 Examples

### Find emails older than 2 years
1. Select "Old emails" radio button
2. Enter `730` days
3. Click Search

### Find emails larger than 25 MB
1. Select "Large emails" radio button
2. Enter `25` MB
3. Click Search

### Find old AND large emails
1. Select "Old AND large emails" radio button
2. Enter `365` days and `10` MB
3. Click Search

## Files Created

- `token.pickle` - Contains your authentication tokens (created after first login)
- `credentials.json` - Your OAuth 2.0 credentials (already created)

## Security Notes

🔒 **Keep these files secure:**
- `credentials.json` - Contains your client secret
- `token.pickle` - Contains your access tokens

Add them to `.gitignore` if using version control:
```
token.pickle
credentials.json
```

## 🔐 Permissions

The app requires full Gmail access:
- **Scope:** `https://mail.google.com/`
- **Permissions:** Read, modify, and delete emails
- **Why:** Permanent deletion requires full access scope

Your credentials are stored locally and never shared.

## 🛠️ Troubleshooting

### "Access blocked" Error
- Add your email as a test user in Google Cloud Console
- See [SETUP_GUIDE.md](SETUP_GUIDE.md) for instructions

### "Insufficient authentication scopes" Error
- Delete `token.pickle`
- Re-run the app to re-authenticate with correct permissions

### "No emails found"
- Try different search criteria
- Increase max results
- Verify emails exist matching your criteria

### Import Errors
```bash
pip install --upgrade -r requirements.txt
```

### Unicode/Download Issues
- See [UNICODE_FIX.md](UNICODE_FIX.md) for language support details

## 💡 Tips

- **Safety first:** Use "Move to trash" instead of permanent delete
- **Start small:** Test with conservative criteria first
- **Backup important emails:** Use download feature before deletion
- **Trash retention:** Gmail keeps trash for 30 days
- **Size culprits:** Large attachments are usually the biggest space consumers

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**Use at your own risk.** Deleting emails is permanent, especially with the permanent delete option. Always review emails carefully before deletion. The authors are not responsible for any data loss.

## 🙏 Acknowledgments

- Built with Google Gmail API
- Uses Tkinter for GUI
- OAuth 2.0 for secure authentication

## 📞 Support

- **Issues:** Open an issue on GitHub
- **Questions:** Check existing issues or documentation first
- **Feature Requests:** Open an issue with the "enhancement" label

---

**Star ⭐ this repo if you find it useful!**
