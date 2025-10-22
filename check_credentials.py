#!/usr/bin/env python3
"""
Pre-commit hook to check for accidentally committed credentials
Run this before committing to ensure no sensitive data is included
"""

import os
import re
import sys
import json
from pathlib import Path


def check_file_for_credentials(file_path):
    """Check a file for potential credential leaks"""
    issues = []
    
    # Skip certain file types that are expected to contain test/sample data
    safe_files = [
        'test_', '_test.py', '.sample.', 'QUICK_REFERENCE.md', 
        'README.md', 'SECURITY.md', 'GITHUB_SETUP.md', 'TESTING.md',
        'check_credentials.py'  # This file itself contains patterns
    ]
    
    if any(safe_pattern in file_path for safe_pattern in safe_files):
        return issues
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
    except (UnicodeDecodeError, IOError):
        # Skip binary files or files we can't read
        return issues
    
    # Placeholders that indicate sample/test data (not real credentials)
    safe_placeholders = [
        'YOUR_API_KEY_HERE', 'YOUR_KEY_HERE', 'PLACEHOLDER', 'SAMPLE', 'EXAMPLE',
        'TEST_KEY', 'DEMO', 'sk_live_your_key_here', 'sk_test_', 'test_key',
        'YOUR_MPAN_HERE', 'YOUR_SERIAL_HERE', 'YYYY-MM-DD'
    ]
    
    # Patterns that might indicate REAL credentials (not samples)
    patterns = [
        (r'sk_live_[a-zA-Z0-9]{25,}', 'Real Octopus API key'),  # Real keys are longer
        (r'OCTOPUS_API_KEY=sk_live_[a-zA-Z0-9]{25,}', 'Real API key in environment variable'),
    ]
    
    for line_num, line in enumerate(lines, 1):
        # Skip lines that contain obvious placeholders
        line_upper = line.upper()
        if any(placeholder.upper() in line_upper for placeholder in safe_placeholders):
            continue
            
        for pattern, description in patterns:
            if re.search(pattern, line, re.IGNORECASE):
                issues.append({
                    'file': file_path,
                    'line': line_num,
                    'description': description,
                    'content': line.strip()
                })
    
    return issues


def check_json_config_files(file_path):
    """Check JSON config files for actual credentials vs samples"""
    if not file_path.endswith('.json'):
        return []
    
    # Skip sample files and test files
    if '.sample.' in file_path or 'test_' in file_path:
        return []
    
    issues = []
    
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Check if this looks like a real config file
        if isinstance(data, dict):
            api_key = data.get('api_key', '')
            mpan = data.get('mpan', '')
            serial = data.get('serial_number', '')
            
            # Placeholders that indicate this is sample data
            safe_placeholders = [
                'YOUR_API_KEY_HERE', 'PLACEHOLDER', 'SAMPLE', 'EXAMPLE',
                'TEST_KEY', 'DEMO', 'your_key_here', 'sk_live_your_key_here'
            ]
            
            # Check for real API key (not placeholder)
            if api_key and api_key.startswith('sk_live_'):
                if not any(placeholder.lower() in api_key.lower() for placeholder in safe_placeholders):
                    if len(api_key) > 20:  # Real keys are longer than samples
                        issues.append({
                            'file': file_path,
                            'line': 0,
                            'description': 'Real API key detected in JSON file',
                            'content': f'api_key: {api_key[:10]}...'
                        })
            
            # Only flag MPAN if it's not a common test number
            if mpan and mpan.isdigit() and len(mpan) == 13:
                test_mpans = ['1900091197530', '1234567890123', '0000000000000']
                if mpan not in test_mpans:
                    issues.append({
                        'file': file_path,
                        'line': 0,
                        'description': 'Real MPAN detected in JSON file',
                        'content': f'mpan: {mpan}'
                    })
    
    except (json.JSONDecodeError, IOError):
        pass
    
    return issues


def get_staged_files():
    """Get list of files staged for commit"""
    import subprocess
    
    try:
        result = subprocess.run(['git', 'diff', '--cached', '--name-only'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return [f.strip() for f in result.stdout.split('\n') if f.strip()]
    except FileNotFoundError:
        # Git not available, check all files
        pass
    
    # Fallback: check common file types
    extensions = ['.py', '.json', '.md', '.txt', '.env', '.yml', '.yaml']
    files = []
    for ext in extensions:
        files.extend(Path('.').glob(f'**/*{ext}'))
    
    return [str(f) for f in files if f.is_file()]


def main():
    """Main credential check function"""
    print("🔍 Checking for accidentally committed credentials...")
    
    # Files that should never be committed
    forbidden_files = [
        'octopus_config.json',
        '.env',
        '.env.local',
        '.env.production'
    ]
    
    # Check for forbidden files
    forbidden_found = []
    for file_path in forbidden_files:
        if os.path.exists(file_path):
            # Check if it's tracked by git
            import subprocess
            try:
                result = subprocess.run(['git', 'ls-files', file_path], 
                                      capture_output=True, text=True)
                if result.returncode == 0 and result.stdout.strip():
                    forbidden_found.append(file_path)
            except FileNotFoundError:
                # If git is not available, assume it might be committed
                forbidden_found.append(file_path)
    
    if forbidden_found:
        print("❌ FORBIDDEN FILES DETECTED:")
        for file_path in forbidden_found:
            print(f"   - {file_path}")
        print("\nThese files contain credentials and should not be committed!")
        print("Run: git rm --cached <filename> to remove from tracking")
        return False
    
    # Check staged files for credential patterns
    staged_files = get_staged_files()
    all_issues = []
    
    for file_path in staged_files:
        if os.path.exists(file_path):
            issues = check_file_for_credentials(file_path)
            issues.extend(check_json_config_files(file_path))
            all_issues.extend(issues)
    
    if all_issues:
        print("❌ POTENTIAL CREDENTIALS DETECTED:")
        for issue in all_issues:
            print(f"   📁 {issue['file']}:{issue['line']}")
            print(f"      {issue['description']}")
            print(f"      Content: {issue['content'][:100]}...")
            print()
        
        print("Please review these files and remove any real credentials!")
        print("Use sample files (*.sample.*) or environment variables instead.")
        return False
    
    print("✅ No credential issues detected!")
    return True


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)