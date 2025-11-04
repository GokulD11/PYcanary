# pycanary/deploy.py
import os
import configparser
import logging

# Define some decoy files to create
DECOY_FILES = {
    "C:\\Users\\Public\\Documents\\company_passwords.txt": "admin:password123\nsupport:support!@#",
    "C:\\Users\\Public\\Downloads\\secret_project_plans.docx": "",
    "C:\\Temp\\aws_keys.ini": "[default]\naws_access_key_id=AKIA...REDACTED...\naws_secret_access_key=...REDACTED..."
}

def create_decoys(config_file="config.ini"):
    """
    Creates decoy files on the filesystem and adds them to the config.ini.
    """
    print(f"--- Deploying Decoy 'Canary' Files ---")
    
    # Load the existing config
    config = configparser.ConfigParser()
    config.read(config_file)
    
    if 'MonitorPaths' not in config:
        config['MonitorPaths'] = {}
        
    existing_paths = list(config['MonitorPaths'].values())
    
    for file_path, content in DECOY_FILES.items():
        if file_path in existing_paths:
            print(f"[SKIPPED] {file_path} (already in config)")
            continue
            
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            # Create the decoy file with content
            with open(file_path, 'w') as f:
                f.write(content)
            
            # Add the new file to the config object
            new_key = f"decoy{len(config['MonitorPaths']) + 1}"
            config['MonitorPaths'][new_key] = file_path
            
            print(f"[CREATED] {file_path}")
            
        except PermissionError:
            print(f"[ERROR] Permission denied: Could not create {file_path}. Try running as Administrator.")
        except Exception as e:
            print(f"[ERROR] Could not create {file_path}: {e}")
            
    # Write the updated paths back to config.ini
    try:
        with open(config_file, 'w') as f:
            config.write(f)
        print(f"\n--- Successfully updated {config_file} ---")
    except Exception as e:
        print(f"\n[ERROR] Failed to write to {config_file}: {e}")