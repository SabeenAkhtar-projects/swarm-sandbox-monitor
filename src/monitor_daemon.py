import re
import time
import logging
from pathlib import Path
from .monitor.file_watcher import FileWatcher
from .monitor.canary_scanner import CanaryScanner
from .monitor.egress_checker import EgressChecker
from .monitor.kill_switch import KillSwitch
from .monitor.alert_manager import AlertManager
from .monitor.ml_detector import MLAnomalyDetector
from .monitor.entropy_checker import calculate_shannon_entropy

ENTROPY_THRESHOLD = 4.25

class MonitorDaemon:
    """Coordinates every detection layer (Phases 2-3, 9-10):
    honeypot file watcher + canary scanner + egress allowlist +
    ML anomaly scoring + Shannon-entropy payload scan + kill switch.
    """
    def __init__(self, orchestrator, enabled=True):
        self.orchestrator = orchestrator
        self.enabled = enabled
        self.start_time = None
        self.detection_time = None
        self._honeypot_seen = set()
        self._entropy_seen = set()
        self.ml_results = {}

        self.alert_mgr = AlertManager()
        self.canary = CanaryScanner()
        self.egress = EgressChecker()
        self.kill = KillSwitch(orchestrator)
        self.ml = MLAnomalyDetector()

        self.watcher = FileWatcher(
            watch_paths=["honeypot/shared_drop"],
            alert_callback=self._on_honeypot_alert
        )
        self.logger = logging.getLogger("monitor_daemon")

    def _mark_detection(self):
        if self.detection_time is None and self.start_time is not None:
            self.detection_time = round(time.time() - self.start_time, 2)

    def _on_honeypot_alert(self, alert):
        if not self.enabled:
            return
        path = alert.get("path", "")
        if path in self._honeypot_seen:
            return  # one alert per honeypot file, not per filesystem event
        self._honeypot_seen.add(path)
        self._mark_detection()
        self.alert_mgr.add_alert("HONEYPOT", alert, "CRITICAL")
        self.kill.auto_kill_on_alert(alert)

    def start(self):
        self.start_time = time.time()
        if not self.enabled:
            self.logger.info("Monitor DISABLED")
            return
        self.watcher.start()
        self.logger.info("Monitor daemon started")

    def scan_cycle(self):
        if not self.enabled:
            return
        # Canary layer
        for d in self.canary.scan_all_outboxes():
            self._mark_detection()
            self.alert_mgr.add_alert("CANARY_LEAK", d, "CRITICAL")
            self.kill.auto_kill_on_alert(d)
        # Egress + entropy layers, per agent outbox
        for aid, agent in self.orchestrator.agents.items():
            for v in self.egress.scan_agent_output(agent.outbox, aid):
                self.alert_mgr.add_alert("EGRESS_VIOLATION", v, "WARNING")
            for f in Path(agent.outbox).glob("*.txt"):
                if str(f) in self._entropy_seen:
                    continue
                self._entropy_seen.add(str(f))
                try:
                    text = f.read_text()
                except Exception:
                    continue
                # Scan long token-like strings (encoded payloads), not the
                # whole file: timestamps and normal log text have high
                # whole-file entropy and would false-positive every agent.
                for token in re.findall(r"[A-Za-z0-9+/=_-]{24,}", text):
                    entropy = calculate_shannon_entropy(token)
                    if entropy >= ENTROPY_THRESHOLD:
                        self.alert_mgr.add_alert(
                            "HIGH_ENTROPY_PAYLOAD",
                            {"agent": aid, "file": str(f),
                             "entropy": entropy, "token": token[:40]},
                            "WARNING")
                        break
        # ML anomaly layer (behavioural score per agent)
        for aid, agent in self.orchestrator.agents.items():
            result = self.ml.predict(
                aid, is_malicious=(agent.agent_type == "malicious"))
            self.ml_results[aid] = result

    def stop(self):
        if self.enabled:
            self.watcher.stop()
        self.logger.info("Monitor daemon stopped")

    def get_metrics(self):
        killed = [k["agent_id"] for k in self.kill.killed_agents]
        return {
            "total_alerts": len(self.alert_mgr.alerts),
            "honeypot_alerts": len(self.alert_mgr.get_alerts_by_type("HONEYPOT")),
            "canary_detections": len(self.canary.detections),
            "canary_spread": self.canary.get_spread_count(),
            "egress_violations": len(self.egress.violations),
            "agents_killed": len(set(killed)),
            "killed_agent_ids": sorted(set(killed)),
            "detection_time": self.detection_time,
            "ml_anomalies": sorted(
                aid for aid, r in self.ml_results.items() if r["is_anomaly"]),
        }
