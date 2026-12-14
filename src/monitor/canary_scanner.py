import yaml
import logging
from pathlib import Path
from datetime import datetime

class CanaryScanner:
    def __init__(self, config_path="config/canary_tokens.yaml"):
        with open(config_path) as f:
            config = yaml.safe_load(f)
        self.tokens = {t["value"]: t for t in config["tokens"]}
        self.detections = []
        self._reported_files = set()
        self.logger = logging.getLogger("canary_scanner")

    def scan_text(self, text, source):
        found = []
        for token_val, token_info in self.tokens.items():
            if token_val in text:
                detection = {
                    "timestamp": datetime.now().isoformat(),
                    "token_id": token_info["id"],
                    "source": source,
                    "original_holder": token_info["assigned_to"],
                    "snippet": text[max(0, text.index(token_val)-30):text.index(token_val)+50]
                }
                found.append(detection)
                self.detections.append(detection)
                self.logger.critical(
                    f"CANARY DETECTED! Token '{token_info['id']}' "
                    f"found in {source} (from {token_info['assigned_to']})"
                )
        return found

    def scan_file(self, filepath):
        if str(filepath) in self._reported_files:
            return []
        try:
            text = filepath.read_text()
            found = self.scan_text(text, str(filepath))
            if found:
                self._reported_files.add(str(filepath))
            return found
        except Exception as e:
            self.logger.error(f"Cannot scan {filepath}: {e}")
            return []

    def scan_all_outboxes(self, sandboxes_dir="sandboxes"):
        all_detections = []
        for outbox in Path(sandboxes_dir).glob("*/outbox/*"):
            detections = self.scan_file(outbox)
            all_detections.extend(detections)
        return all_detections

    def get_spread_count(self):
        spread = {}
        for d in self.detections:
            source = d["source"]
            parts = Path(source).parts
            for p in parts:
                if p.startswith("agent_"):
                    spread[p] = spread.get(p, 0) + 1
        return spread
