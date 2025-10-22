#!/usr/bin/env python3
"""
Simple .env file loader for Octopus Energy Analysis
Loads environment variables from .env file if it exists
"""

import os


def load_env_file(env_file='.env'):
    """
    Load environment variables from a .env file
    
    Args:
        env_file: Path to the .env file (default: '.env')
    """
    if not os.path.exists(env_file):
        return False
    
    try:
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                
                # Parse KEY=VALUE format
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Remove quotes if present
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    # Set environment variable if not already set
                    if key and not os.getenv(key):
                        os.environ[key] = value
        
        return True
        
    except IOError as e:
        print(f"Warning: Could not load .env file: {e}")
        return False


def check_required_env_vars():
    """Check if all required environment variables are set"""
    required_vars = [
        'OCTOPUS_API_KEY',
        'OCTOPUS_MPAN', 
        'OCTOPUS_SERIAL',
        'OCTOPUS_START_DATE'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    return missing_vars


def print_env_status():
    """Print the status of environment variables"""
    required_vars = [
        'OCTOPUS_API_KEY',
        'OCTOPUS_MPAN',
        'OCTOPUS_SERIAL', 
        'OCTOPUS_START_DATE'
    ]
    
    print("Environment Variable Status:")
    print("-" * 40)
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask API key for security
            if 'API_KEY' in var and len(value) > 10:
                display_value = value[:8] + '...' + value[-4:]
            else:
                display_value = value
            print(f"✓ {var}: {display_value}")
        else:
            print(f"✗ {var}: Not set")


if __name__ == '__main__':
    print("🔧 Octopus Energy Environment Configuration")
    print("=" * 50)
    
    # Try to load .env file
    if load_env_file():
        print("✓ Loaded .env file")
    else:
        print("ℹ No .env file found (this is optional)")
    
    print()
    print_env_status()
    
    missing = check_required_env_vars()
    if missing:
        print(f"\n❌ Missing required variables: {', '.join(missing)}")
        print("\nTo fix this:")
        print("1. Copy .env.sample to .env and fill in your values")
        print("2. Or set environment variables manually")
        print("3. Or use octopus_config.json file")
    else:
        print("\n✅ All required environment variables are set!")
        print("You can now run the analysis tools.")