# Contributing to Gmail Cleanup Tool

Thank you for considering contributing to the Gmail Cleanup Tool! 

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue with:
- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your Python version and OS

### Suggesting Features

Feature suggestions are welcome! Please open an issue describing:
- The feature you'd like to see
- Why it would be useful
- Any implementation ideas you have

### Pull Requests

1. Fork the repository
2. Create a new branch (`git checkout -b feature/your-feature-name`)
3. Make your changes
4. Test thoroughly
5. Commit with clear messages
6. Push to your fork
7. Open a Pull Request

### Code Style

- Follow PEP 8 guidelines
- Add comments for complex logic
- Update documentation as needed
- Test your changes before submitting

### Testing

Before submitting a PR:
- Test both CLI and GUI versions
- Verify authentication flow works
- Test search, download, and delete operations
- Check Unicode handling with international characters

## Development Setup

```powershell
# Clone your fork
git clone https://github.com/YOUR_USERNAME/gmail-cleanup.git
cd gmail-cleanup

# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Set up your credentials.json
# (See SETUP_GUIDE.md)
```

## Questions?

Feel free to open an issue for any questions about contributing!
