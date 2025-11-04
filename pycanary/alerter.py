# pycanary/alerter.py
import logging
import sys
import requests
import json
from desktop_notifier import DesktopNotifier
from . import config

# --- Globals ---
WEBHOOK_URL = None
DESKTOP_NOTIFY = False
NOTIFIER = None

def setup_logging():
    """Configures the main logger AND alert settings."""
    global WEBHOOK_URL, DESKTOP_NOTIFY, NOTIFIER
    
    # Load config
    WEBHOOK_URL, DESKTOP_NOTIFY = config.get_alerting_config()
    
    # Setup logger
    log_file = config.get_log_file()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Setup desktop notifier if enabled
    if DESKTOP_NOTIFY:
        try:
            NOTIFIER = DesktopNotifier()
            logging.info("Desktop notifications enabled.")
        except Exception as e:
            logging.error(f"Failed to initialize desktop notifier: {e}")
            NOTIFIER = None

def send_webhook(message: str, level: str):
    """Sends the alert to a Discord webhook."""
    if not WEBHOOK_URL:
        return # Do nothing if URL is not set

    # Set color based on severity
    color = "15158332" # Red for error/warning
    if level == "info":
        color = "3066993" # Green for info

    payload = {
        "embeds": [{
            "title": f"PyCanary Alert: {level.upper()}",
            "description": f"```{message}```", # Code block formatting
            "color": color
        }]
    }
    
    try:
        requests.post(WEBHOOK_URL, data=json.dumps(payload), headers={"Content-Type": "application/json"})
    except Exception as e:
        logging.error(f"Failed to send webhook: {e}")

def send_desktop_notification(message: str, level: str):
    """Sends a native desktop notification."""
    if not NOTIFIER:
        return
        
    try:
        NOTIFIER.send(
            title=f"PyCanary Alert: {level.upper()}",
            message=message
        )
    except Exception as e:
        # This can fail for many reasons, don't crash the app
        logging.error(f"Failed to send desktop notification: {e}")


def log_alert(message: str, level: str = "info"):
    """
    Logs an alert message to all configured destinations.
    This is now our main alerting function.
    """
    # 1. Log to console and file
    if level == "info":
        logging.info(message)
    elif level == "warning":
        logging.warning(message)
    elif level == "error":
        logging.error(message)
        
    # 2. Send to Webhook (if high severity)
    if level in ("warning", "error"):
        send_webhook(message, level)
    
    # 3. Send to Desktop (if high severity)
    if level in ("warning", "error"):
        send_desktop_notification(message, level)