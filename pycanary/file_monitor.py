# pycanary/file_monitor.py
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from . import alerter

class FileChangeHandler(FileSystemEventHandler):
    """Logs all file system events using the alerter."""
    
    def on_moved(self, event):
        msg = f"[FILE_MOVED] {event.src_path} -> {event.dest_path}"
        alerter.log_alert(msg, level="warning")

    def on_created(self, event):
        msg = f"[FILE_CREATED] {event.src_path}"
        alerter.log_alert(msg, level="warning")

    def on_deleted(self, event):
        msg = f"[FILE_DELETED] {event.src_path}"
        alerter.log_alert(msg, level="warning")

    def on_modified(self, event):
        msg = f"[FILE_MODIFIED] {event.src_path}"
        alerter.log_alert(msg, level="warning")

def start_monitoring(paths: list):
    """Starts file monitoring on a list of paths."""
    if not paths:
        alerter.log_alert("No paths configured for file monitoring.", level="warning")
        return None

    event_handler = FileChangeHandler()
    observer = Observer()
    
    for path in paths:
        alerter.log_alert(f"Starting to monitor: {path}", level="info")
        observer.schedule(event_handler, path, recursive=True)
    
    observer.start()
    return observer