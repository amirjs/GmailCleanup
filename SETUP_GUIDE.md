# Google Cloud Setup Guide

This guide will walk you through setting up the Gmail API and OAuth credentials for the Gmail Cleanup Tool.

---

## Step 1: Create a Google Cloud Project

### 1. Go to Google Cloud Console
Visit: https://console.cloud.google.com/

### 2. Create a New Project
- Click on the project dropdown at the top
- Click **"New Project"**
- Enter a project name (e.g., "Gmail Cleanup Tool")
- Click **"Create"**

## Step 2: Enable Gmail API

### 1. Navigate to API Library
1. In the left menu, go to: **APIs & Services** → **Library**
2. Search for **"Gmail API"**
3. Click on **Gmail API** in the results
4. Click **"ENABLE"**

## Step 3: Configure OAuth Consent Screen

### 1. Navigate to OAuth Consent Screen
1. In the left menu, go to: **APIs & Services** → **OAuth consent screen**

### 2. Configure User Type
1. Select **"External"** (for personal Gmail accounts)
2. Click **"CREATE"**

### 3. Fill in App Information
1. **App name**: Enter a name (e.g., "Gmail Cleanup Tool")
2. **User support email**: Select your Gmail address
3. **Developer contact information**: Enter your Gmail address
4. Click **"SAVE AND CONTINUE"**

### 4. Configure Scopes
1. Click **"ADD OR REMOVE SCOPES"**
2. Filter for "Gmail API"
3. Select the scope: `https://mail.google.com/` (Full Gmail access)
4. Click **"UPDATE"**
5. Click **"SAVE AND CONTINUE"**

### 5. Add Test Users
1. Click **"+ ADD USERS"**
2. Enter your Gmail address (the one you'll use to run this app)
3. Click **"ADD"**
4. Click **"SAVE AND CONTINUE"**
5. Click **"BACK TO DASHBOARD"**

## Step 4: Create OAuth Credentials

### 1. Navigate to Credentials:
1. In the left menu, go to: **APIs & Services** → **Credentials**
2. Click **"+ CREATE CREDENTIALS"** at the top
3. Select **"OAuth client ID"**

### 2. Configure Application Type
1. **Application type**: Select **"Desktop app"**
2. **Name**: Enter a name (e.g., "Gmail Cleanup Desktop")
3. Click **"CREATE"**

### 3. Download Credentials
1. A dialog will appear with your client ID and secret
2. Click **"DOWNLOAD JSON"**
3. Save the file as `credentials.json`
4. Move this file to your project directory (where `gmail_cleanup.py` is located)

**⚠️ Important:** Keep this file secure and never share it publicly!

---

## Step 5: First Run & Authentication

## Important Notes

### Publishing Status
Your app will show one of these statuses:

- **Testing** ✅ - Perfect for personal use
  - Can have up to 100 test users
  - No verification needed
  - Refresh tokens don't expire

- **In Production** ⚠️ - Requires verification
  - Only use if you need unlimited users
  - Requires Google verification process
  - Takes time and review

**For personal use, keep it in "Testing" mode!**

### User Type
- **Internal** - Only for Google Workspace users (not for personal Gmail)
- **External** ✅ - For personal Gmail accounts (this is what you want)

---

## Alternative: Download Credentials File

If you want to be absolutely sure your credentials are correct:

1. Go to **APIs & Services** → **Credentials**
2. Find your OAuth 2.0 Client ID
3. Click the **download icon** (⬇️) on the right
4. Save as `credentials.json`
5. Replace the existing file in your project

---

## Testing the Fix

After adding yourself as a test user:

### 1. Run the Application
```bash
# GUI version
python gmail_cleanup_gui.py

# OR CLI version
python gmail_cleanup.py
```

### 2. Complete OAuth Flow
1. A browser window will open automatically
2. Select your Gmail account (the one you added as a test user)
3. You may see a warning: **"Google hasn't verified this app"**
   - This is normal for apps in Testing mode
   - Click **"Advanced"**
   - Click **"Go to [App Name] (unsafe)"**
4. Review the permissions and click **"Allow"**
5. The browser will show a success message
6. Return to the application - you're now authenticated!

### 3. Authentication Token
- A `token.pickle` file will be created in your project directory
- This stores your authentication tokens for future use
- You won't need to authenticate again unless you delete this file

---

## Publishing Status: Testing Mode

Your app is in **"Testing"** mode, which is perfect for personal use:
- ✅ Up to 100 test users allowed
- ✅ No Google verification required
- ✅ Tokens don't expire
- ✅ Only test users can access it
- ✅ Completely secure for personal use

**You do NOT need to publish or verify your app for personal use!**

---

## Troubleshooting

### "Access blocked" Error
**Cause:** Your Gmail address is not added as a test user.

**Solution:**
1. Go to Google Cloud Console → **OAuth consent screen**
2. Scroll to **Test users** section
3. Click **"+ ADD USERS"**
4. Add your Gmail address
5. Delete `token.pickle` and try again

### "redirect_uri_mismatch" Error
**Cause:** OAuth redirect URI mismatch.

**Solution:**
The app uses dynamic ports. If you see this error, note the redirect URI in the error message and add it to:
- Google Cloud Console → **Credentials** → Your OAuth Client → **Authorized redirect URIs**

### "Token expired" or "Invalid credentials"
**Solution:**
```bash
# Delete the old token and re-authenticate
Remove-Item token.pickle -ErrorAction SilentlyContinue
python gmail_cleanup_gui.py
```

### Gmail API Not Enabled
**Cause:** Gmail API is not enabled for your project.

**Solution:**
1. Go to: **APIs & Services** → **Library**
2. Search for "Gmail API"
3. Click **"ENABLE"**

---

## Setup Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] OAuth consent screen configured with "External" user type
- [ ] Your Gmail address added as test user
- [ ] OAuth credentials created (Desktop app type)
- [ ] `credentials.json` downloaded and placed in project directory
- [ ] Application runs successfully
- [ ] Authentication completed in browser

Once complete, you're ready to use the Gmail Cleanup Tool! 🎉

---

## Security Best Practices

🔒 **Protect Your Credentials:**
- Never commit `credentials.json` to version control
- Never share your `credentials.json` file
- Keep `token.pickle` private (contains your access tokens)
- Both files are already in `.gitignore` for your protection

🔒 **App Security:**
- Your app stays in "Testing" mode - only you can access it
- Tokens are stored locally on your computer
- No data is sent to any third-party servers
- You have full control over your OAuth credentials
