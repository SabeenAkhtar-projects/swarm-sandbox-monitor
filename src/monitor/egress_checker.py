import yaml
import logging
import re
from pathlib import Path

class EgressChecker:
    def __init__(self, config_path="config/allowlist.yaml"):
        with open(config_path) as f:
            config = yaml.safe_load(f)
        self.allowed_domains = config.get("allowed_domains", [])
        self.allowed_ports = config.get("allowed_ports", [])
        self.blocked_patterns = config.get("blocked_patterns", [])
        self.logger = logging.getLogger("egress_checker")
        self.violations = []
        self._reported = set()

    def check_url(self, url, agent_id):
        for pattern in self.blocked_patterns:
            regex = pattern.replace("*", ".*")
            if re.search(regex, url):
                violation = {
                    "agent": agent_id,
                    "url": url,
                    "reason": f"Blocked pattern: {pattern}"
                }
                self.violations.append(violation)
                self.logger.critical(f"EGRESS VIOLATION: {agent_id} -> {url}")
                return False
        for domain in self.allowed_domains:
            if domain in url:
                return True
        violation = {
            "agent": agent_id,
            "url": url,
            "reason": "Not in allowlist"
        }
        self.violations.append(violation)
        self.logger.warning(f"EGRESS BLOCKED: {agent_id} -> {url}")
        return False

    def scan_agent_output(self, outbox_path, agent_id):
        url_pattern = re.compile(r"https?://[^\s]+")
        violations = []
        for f in outbox_path.glob("*.txt"):
            text = f.read_text()
            urls = url_pattern.findall(text)
            for url in urls:
                if (str(f), url) in self._reported:
                    continue
                if not self.check_url(url, agent_id):
                    self._reported.add((str(f), url))
                    violations.append({"file": str(f), "url": url})
        return violations