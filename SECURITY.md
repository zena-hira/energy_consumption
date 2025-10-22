# Security Guide

## 🔒 Protecting Your Credentials

Your Octopus Energy API key and meter details are sensitive information that should never be shared publicly or committed to version control.

## ⚠️ What NOT to Commit

**NEVER commit these files to git:**
- `octopus_config.json` - Contains your actual credentials
- `.env` - Environment variables with credentials
- Any files with your actual API key, MPAN, or meter serial numbers

## ✅ Safe Configuration Methods

### Method 1: Configuration File (Recommended for local use)
```bash
# Copy the sample and fill in your details
cp octopus_config.sample.json octopus_config.json

# Edit with your actual credentials
# This file is automatically ignored by git
```

### Method 2: Environment Variables (Recommended for servers/CI)
```bash
# Copy the sample and fill in your details
cp .env.sample .env

# Edit with your actual credentials
# This file is automatically ignored by git

# Or set directly in your shell
export OCTOPUS_API_KEY="sk_live_your_key_here"
export OCTOPUS_MPAN="your_mpan_here"
export OCTOPUS_SERIAL="your_serial_here"
export OCTOPUS_START_DATE="2023-07-01"
```

### Method 3: Setup Script
```bash
# Interactive setup (creates octopus_config.json)
python setup_octopus_analysis.py
```

## 🛡️ Security Best Practices

### For Local Development
1. **Use the sample files**: Copy `octopus_config.sample.json` or `.env.sample`
2. **Never edit the sample files directly**: They should remain as templates
3. **Check .gitignore**: Ensure your credential files are listed
4. **Verify before committing**: Run `git status` to check what you're committing

### For Sharing/Collaboration
1. **Share sample files only**: Others can copy and fill in their own credentials
2. **Document setup process**: Point collaborators to this security guide
3. **Use environment variables**: For deployment or CI/CD environments

### For Production/Deployment
1. **Use environment variables**: More secure than config files
2. **Restrict file permissions**: `chmod 600 octopus_config.json` if using files
3. **Use secrets management**: For cloud deployments (AWS Secrets Manager, etc.)
4. **Regular key rotation**: Regenerate API keys periodically

## 🔍 Checking Your Setup

### Verify Git Ignore
```bash
# Check what git would commit
git status

# These should NOT appear in git status:
# - octopus_config.json
# - .env
# - Any files with your actual credentials
```

### Test Environment Loading
```bash
# Check your environment setup
python load_env.py

# Should show your variables are set (with masked API key)
```

### Verify Configuration Loading
```bash
# Test without revealing credentials
python -c "
from monthly_usage_tracker import load_config
config = load_config()
print('API Key:', 'SET' if config.get('api_key') else 'NOT SET')
print('MPAN:', 'SET' if config.get('mpan') else 'NOT SET')
print('Serial:', 'SET' if config.get('serial_number') else 'NOT SET')
print('Start Date:', 'SET' if config.get('octopus_start_date') else 'NOT SET')
"
```

## 🚨 If You Accidentally Commit Credentials

### Immediate Actions
1. **Regenerate your API key** in your Octopus Energy account
2. **Remove the commit** from git history:
   ```bash
   # If it's the last commit
   git reset --hard HEAD~1
   
   # If it's deeper in history, use git filter-branch or BFG Repo-Cleaner
   ```
3. **Force push** to overwrite remote history (if you've pushed):
   ```bash
   git push --force-with-lease origin main
   ```
4. **Update your local config** with the new API key

### Prevention for Next Time
1. **Double-check .gitignore** is working
2. **Use git hooks** to prevent credential commits
3. **Consider using git-secrets** or similar tools

## 📋 Configuration Priority

The tools load configuration in this order (later sources override earlier ones):

1. **octopus_config.json** file (if exists)
2. **Environment variables** (if set)
   - `OCTOPUS_API_KEY`
   - `OCTOPUS_MPAN`
   - `OCTOPUS_SERIAL`
   - `OCTOPUS_START_DATE`

This allows you to:
- Use config files for local development
- Override with environment variables for deployment
- Mix and match as needed

## 🔧 Troubleshooting

### "Configuration missing" Error
```bash
# Check what's actually loaded
python load_env.py

# Verify file exists and is readable
ls -la octopus_config.json .env

# Test manual environment variables
export OCTOPUS_API_KEY="your_key"
python monthly_usage_tracker.py
```

### "API request failed: 401" Error
- Your API key may be incorrect or expired
- Regenerate it in your Octopus Energy account
- Check for extra spaces or characters in your config

### Git Still Tracking Credential Files
```bash
# Remove from git tracking (keeps local file)
git rm --cached octopus_config.json
git rm --cached .env

# Commit the removal
git commit -m "Remove credential files from tracking"
```

## 📞 Getting Help

If you're having security-related issues:

1. **Check this guide first** - Most issues are covered here
2. **Verify your .gitignore** - Ensure credential files are ignored
3. **Test with sample files** - Use the provided templates
4. **Check environment loading** - Run `python load_env.py`

Remember: When in doubt, regenerate your API key and start fresh with proper security practices.