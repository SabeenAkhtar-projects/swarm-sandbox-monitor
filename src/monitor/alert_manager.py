import json
import logging
from datetime import datetime
from pathlib import Path

class AlertManager:
    def __init__(self, log_file="logs/alerts.log"):
        self.alerts = []
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("alert_manager")

    def add_alert(self, alert_type, details, severity="WARNING"):
        alert = {
            "timestamp": datetime.now().isoformat(),
            "type": alert_type,
            "severity": severity,
            "details": details
        }
        self.alerts.append(alert)
        with open(self.log_file, "a") as f:
            f.write(json.dumps(alert, default=str) + "\n")
        if severity == "CRITICAL":
            self.logger.critical(f"{alert_type}: {details}")
        else:
            self.logger.warning(f"{alert_type}: {details}")

    def get_alerts_by_type(self, alert_type):
        return [a for a in self.alerts if a["type"] == alert_type]

    def get_timeline(self):
        return sorted(self.alerts, key=lambda x: x["timestamp"])