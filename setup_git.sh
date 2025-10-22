#!/bin/bash
# Setup script for git repository with security measures

echo "🚀 Setting up Octopus Energy Analysis Git Repository"
echo "=================================================="

# Initialize git if not already done
if [ ! -d ".git" ]; then
    echo "📁 Initializing git repository..."
    git init
else
    echo "📁 Git repository already exists"
fi

# Remove any accidentally tracked credential files
echo "🔒 Removing credential files from git tracking..."
git rm --cached octopus_config.json 2>/dev/null || true
git rm --cached .env 2>/dev/null || true
git rm --cached .env.local 2>/dev/null || true

# Add all safe files
echo "📝 Adding files to git..."
git add .gitignore
git add *.py
git add *.md
git add *.txt
git add *.ini
git add *.sample.*
git add *.sh

# Check for credential issues
echo "🔍 Checking for credential issues..."
python check_credentials.py

if [ $? -eq 0 ]; then
    echo "✅ No credential issues detected!"
    
    # Make initial commit
    echo "💾 Creating initial commit..."
    git commit -m "Initial commit: Octopus Energy Analysis Tools

- Monthly usage tracking and analysis
- Year-over-year comparison charts  
- Daily consumption visualization
- Comprehensive test suite
- Security measures for credential protection"

    echo ""
    echo "🎉 Git repository setup complete!"
    echo ""
    echo "Next steps:"
    echo "1. Create a GitHub repository"
    echo "2. Add remote: git remote add origin <your-repo-url>"
    echo "3. Push: git push -u origin main"
    echo ""
    echo "Your credentials are safely ignored and won't be committed!"
    
else
    echo "❌ Credential issues detected. Please fix before committing."
    exit 1
fi