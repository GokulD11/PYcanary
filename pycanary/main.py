# pycanary/main.py
import time
import typer
import threading # <-- Import threading
from . import config
from . import alerter
from . import file_monitor
from . import proc_monitor # <-- Import proc_monitor
from . import deploy

app = typer.Typer()

@app.command()
def monitor():
    """
    Starts PyCanary: monitors files and processes based on config.ini.
    """
    # 1. Load config and setup logging
    cfg = config.load_config()
    alerter.setup_logging()
    alerter.log_alert("--- PyCanary Monitor Started ---", level="info")
    
    # 2. Start File Monitoring
    monitor_paths = config.get_monitor_paths()
    file_observer = file_monitor.start_monitoring(monitor_paths)
    
    # 3. Start Process Monitoring in a new thread
    proc_names, proc_keywords = config.get_process_config()
    
    # We run this in a 'daemon' thread so it automatically
    # closes when the main app (Ctrl+C) closes.
    proc_thread = threading.Thread(
        target=proc_monitor.start_monitoring,
        args=(proc_names, proc_keywords),
        daemon=True
    )
    proc_thread.start() # <-- Start the thread
    
    # 4. Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        if file_observer:
            file_observer.stop()
            file_observer.join()
        alerter.log_alert("--- PyCanary Monitor Stopped ---", level="info")

# --- NEW COMMAND ---
@app.command()
def deploy_decoys():
    """
    Creates decoy files on the filesystem and adds them to config.ini.
    Run this once to set up your 'canary' files.
    """
    deploy.create_decoys()

# This allows running 'python -m pycanary.main'
if __name__ == "__main__":
    app()