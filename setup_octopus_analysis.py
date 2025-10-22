#!/usr/bin/env python3
"""
Setup script to help configure Octopus Energy analysis
"""

import os
import json
from datetime import datetime

def get_account_info():
    """Helper to fetch and display account information"""
    api_key = input("Enter your Octopus Energy API key: ").strip()
    
    if not api_key:
        print("API key is required!")
        return
    
    try:
        from octopus_energy_analyzer import OctopusEnergyAPI
        
        api = OctopusEnergyAPI(api_key)
        account_info = api.get_account_info()
        
        print("\nAccount Information:")
        print("="*40)
        
        for account in account_info.get('results', []):
            print(f"Account Number: {account.get('number')}")
            
            for property_info in account.get('properties', []):
                print(f"\nProperty: {property_info.get('address_line_1', 'N/A')}")
                
                # Electricity meters
                for meter_point in property_info.get('electricity_meter_points', []):
                    mpan = meter_point.get('mpan')
                    print(f"\nElectricity Meter:")
                    print(f"  MPAN: {mpan}")
                    
                    for meter in meter_point.get('meters', []):
                        serial = meter.get('serial_number')
                        print(f"  Serial Number: {serial}")
                        
                        # Save configuration
                        config = {
                            'api_key': api_key,
                            'mpan': mpan,
                            'serial_number': serial
                        }
                        
                        with open('octopus_config.json', 'w') as f:
                            json.dump(config, f, indent=2)
                        
                        print(f"\nConfiguration saved to 'octopus_config.json'")
                        
                        # Get switch date
                        while True:
                            switch_date = input("\nEnter the date you switched to Octopus (YYYY-MM-DD): ").strip()
                            try:
                                datetime.strptime(switch_date, '%Y-%m-%d')
                                config['octopus_start_date'] = switch_date
                                
                                with open('octopus_config.json', 'w') as f:
                                    json.dump(config, f, indent=2)
                                
                                print("Configuration updated with switch date!")
                                break
                            except ValueError:
                                print("Invalid date format. Please use YYYY-MM-DD")
                        
                        return config
                        
    except Exception as e:
        print(f"Error fetching account info: {e}")
        print("Please check your API key is correct.")

def main():
    print("Octopus Energy Analysis Setup")
    print("="*30)
    print("\nTo get your API key:")
    print("1. Log into your Octopus Energy account")
    print("2. Go to Settings > API Access")  
    print("3. Copy your API key")
    print("\nNote: Your API key should look like 'sk_live_...'")
    
    config = get_account_info()
    
    if config:
        print(f"\nSetup complete! You can now run:")
        print(f"python octopus_energy_analyzer.py")

if __name__ == "__main__":
    main()