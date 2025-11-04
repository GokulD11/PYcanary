# pycanary/alerter.py
import logging
import sys
import requests
import json
from desktop_notifier import DesktopNotifier
from plyer import notification
from . import config

# --- Globals ---
WEBHOOK_URL = None
DESKTOP_NOTIFY = False
NOTIFIER = None

def _str_to_bool(val):
    """Normalize config values like 'true', '1', 'yes' to a Python bool."""
    if isinstance(val, bool):
        return val
    if val is None:
        return False
    return str(val).strip().lower() in ("1", "true", "yes", "on")

def setup_logging():
    """Configures the main logger AND alert settings."""
    global WEBHOOK_URL, DESKTOP_NOTIFY, NOTIFIER

    # Load config
    WEBHOOK_URL, DESKTOP_NOTIFY = config.get_alerting_config()
    DESKTOP_NOTIFY = _str_to_bool(DESKTOP_NOTIFY)  # normalize value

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
            # Try default constructor first
            NOTIFIER = DesktopNotifier()
            logging.info("Desktop notifications enabled (DesktopNotifier()).")
        except TypeError:
            # Some DesktopNotifier variants require an app_name kwarg
            try:
                NOTIFIER = DesktopNotifier(app_name="PyCanary")
                logging.info("Desktop notifications enabled (DesktopNotifier(app_name=...)).")
            except Exception as e:
                logging.error(f"Failed to initialize desktop notifier: {e}")
                NOTIFIER = None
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

# def send_desktop_notification(message: str, level: str):
#     print("Desktop!!!!!!!")
#     """Sends a native desktop notification (safe, tolerant wrapper)."""
#     if not DESKTOP_NOTIFY:
#         return
#     if NOTIFIER is None:
#         logging.debug("Desktop notifier not initialized; skipping desktop notification.")
#         return

#     title = f"PyCanary Alert: {level.upper()}"
#     try:
#         # Try common method names depending on the notifier implementation
#         if hasattr(NOTIFIER, "send"):
#             NOTIFIER.send(title=title, message=message)
#         elif hasattr(NOTIFIER, "notify"):
#             # some notifiers use notify()
#             NOTIFIER.notify(title=title, message=message)
#         else:
#             # fallback: try calling as a function if callable
#             if callable(NOTIFIER):
#                 NOTIFIER(title=title, message=message)
#             else:
#                 logging.error("Desktop notifier has no usable send/notify method.")
#     except Exception as e:
#         # This can fail for many reasons; don't crash the app
#         logging.error(f"Failed to send desktop notification: {e}")

def send_desktop_notification(message: str, level: str):
    """Sends a native desktop notification using Plyer."""
    if not DESKTOP_NOTIFY:
        return

    title = f"PyCanary Alert: {level.upper()}"
    
    try:
        # This is the core 'plyer' function call
        notification.notify(
            title=title,
            message=message,
            app_name="PyCanary",  # This is good practice
            timeout=10          # Show the notification for 10 seconds
        )
    except Exception as e:
        # This can fail for many reasons (e.g., no GUI); don't crash the app
        logging.error(f"Failed to send desktop notification (plyer): {e}")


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