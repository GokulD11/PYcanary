# pycanary/config.py
import configparser
import sys

# Create a config parser object
config = configparser.ConfigParser()

def load_config(config_file="config.ini"):
    """Reads the config.ini file and loads settings."""
    try:
        config.read_file(open(config_file))
    except FileNotFoundError:
        print(f"Error: {config_file} not found. Please create it.")
        sys.exit(1)

    # Return the loaded settings
    return config

def get_monitor_paths():
    """Returns a list of paths to monitor from the config."""
    paths = []
    if 'MonitorPaths' in config:
        for key, path in config['MonitorPaths'].items():
            paths.append(path)
    return paths

def get_log_file():
    """Returns the path to the log file."""
    if 'Logging' in config and 'logfile' in config['Logging']:
        return config['Logging']['logfile']
    return "pycanary.log" # Default

# pycanary/config.py
# ... (add this function to the end) ...

def get_process_config():
    """Gets the lists of suspicious processes and keywords."""
    names = []
    keywords = []
    if 'SuspiciousProcesses' in config:
        name_str = config['SuspiciousProcesses'].get('process_names', '')
        key_str = config['SuspiciousProcesses'].get('cmd_keywords', '')
        
        if name_str:
            names = [name.strip() for name in name_str.split(',')]
        if key_str:
            keywords = [key.strip() for key in key_str.split(',')]
            
    return names, keywords

# pycanary/config.py

def get_alerting_config():
    """Gets the alerting settings."""
    url = config['Alerting'].get('webhook_url')
    
    # Get desktop_notifications, default to False if not specified
    notify = config['Alerting'].getboolean('desktop_notifications', False)
    
    return url, notify