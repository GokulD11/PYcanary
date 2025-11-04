# pycanary/proc_monitor.py
import psutil
import time
import logging
from . import alerter

# A set to store PIDs (Process IDs) we have already seen and logged
seen_pids = set()

def scan_processes(suspicious_names, cmd_keywords):
    r"""
Signature: psutil.process_iter(attrs=None, ad_value=None)
Docstring:
Return an iterator yielding a :class:`psutil.Process` class instance
for all running processes on the local machine.

Every new :class:`psutil.Process` instance is created internally
and yields all attributes on what specified in *attrs* parameter.
If *attrs* is an empty list it will yield :class:`psutil.Process`
instances with no attributes set.
If *attrs* is ``None`` (default) all process attributes are set.

*ad_value* is the value to be returned by :meth:`psutil.Process.as_dict`
in case an attribute is not retrievable (e.g. ``AccessDenied``).

*attrs* and *ad_value* have the same meaning as in
:meth:`psutil.Process.as_dict`.
If *attrs* includes 'environ' access to process environment
will be slower.

Processes are yielded in PID order.

In case of partial retrieval of a process attribute
(e.g. 'cmdline') the rest of the attribute list will be
set to *ad_value*.

Example:

    >>> import psutil
    >>> for p in psutil.process_iter(['pid', 'name']):
    ...     print(p.info)
    ...
    {'pid': 1, 'name': 'systemd'}
    {'pid': 2, 'name': 'kthreadd'}
    >>>
File:      c:\users\youruser\desktop\pycanary-project\venv\lib\site-packages\psutil\__init__.py
Type:      function
    """
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        if proc.info['pid'] in seen_pids:
            continue
            
        try:
            # 1. Check by process name
            proc_name = proc.info['name']
            if proc_name in suspicious_names:
                msg = f"[SUSPICIOUS_PROCESS] Name: '{proc_name}' (PID: {proc.info['pid']}) | CMD: {' '.join(proc.info['cmdline'])}"
                alerter.log_alert(msg, level="warning")
                seen_pids.add(proc.info['pid'])
                continue # Go to next process
                
            # 2. Check by command line keywords
            cmdline_list = proc.info.get('cmdline') or []
            cmdline = ' '.join(cmdline_list).lower()
            
            if any(keyword in cmdline for keyword in cmd_keywords):
                msg = f"[SUSPICIOUS_KEYWORD] Name: '{proc_name}' (PID: {proc.info['pid']}) | CMD: {' '.join(proc.info['cmdline'])}"
                alerter.log_alert(msg, level="warning")
                seen_pids.add(proc.info['pid'])

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue # Process died or we can't access it, just skip

def start_monitoring(names, keywords, interval_sec=5):
    """Starts the process monitor loop in a new thread."""
    if not names and not keywords:
        logging.info("No processes or keywords configured for monitoring.")
        return
        
    logging.info("Starting process monitor...")
    
    # We run the scanner in a loop
    while True:
        scan_processes(names, keywords)
        time.sleep(interval_sec)
