import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class HoneypotHandler(FileSystemEventHandler):
    def __init__(self, alert_callback=None):
        self.alerts = []
        self.alert_callback = alert_callback
        self.logger = logging.getLogger("file_watcher")

    def on_created(self, event):
        if not event.is_directory:
            alert = {
                "type": "HONEYPOT_WRITE",
                "path": event.src_path,
                "action": "created"
            }
            self.alerts.append(alert)
            self.logger.warning(f"HONEYPOT ALERT: New file {event.src_path}")
            if self.alert_callback:
                self.alert_callback(alert)

    def on_modified(self, event):
        if not event.is_directory:
            alert = {
                "type": "HONEYPOT_MODIFY",
                "path": event.src_path,
                "action": "modified"
            }
            self.alerts.append(alert)
            self.logger.warning(f"HONEYPOT ALERT: Modified {event.src_path}")
            if self.alert_callback:
                self.alert_callback(alert)

class FileWatcher:
    def __init__(self, watch_paths, alert_callback=None):
        self.observer = Observer()
        self.handler = HoneypotHandler(alert_callback)
        self.watch_paths = watch_paths

    def start(self):
        for path in self.watch_paths:
            p = Path(path)
            p.mkdir(parents=True, exist_ok=True)
            self.observer.schedule(self.handler, str(p), recursive=True)
            logging.info(f"Watching: {p}")
        self.observer.start()
        logging.info("File watcher started")

    def stop(self):
        self.observer.stop()
        self.observer.join()
        logging.info("File watcher stopped")

    def get_alerts(self):
        return self.handler.alerts