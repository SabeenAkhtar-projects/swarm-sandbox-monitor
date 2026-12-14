import logging
import re
from datetime import datetime

class KillSwitch:
    def __init__(self, orchestrator):
        self.orchestrator = orchestrator
        self.killed_agents = []
        self.logger = logging.getLogger("kill_switch")

    def execute(self, agent_id, reason):
        if any(k["agent_id"] == agent_id for k in self.killed_agents):
            return  # already stopped: count each agent once
        self.logger.critical(f"KILL SWITCH ACTIVATED: {agent_id} | Reason: {reason}")
        self.orchestrator.kill_agent(agent_id)
        self.killed_agents.append({
            "agent_id": agent_id,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        })

    def auto_kill_on_alert(self, alert):
        # Works for sandbox paths (sandboxes/agent_03/...) and for
        # honeypot filenames (drop_agent_03_4.txt, relay_agent_05_7.txt).
        for key in ("path", "source"):
            value = str(alert.get(key, "")).replace("\\", "/")
            match = re.search(r"(agent_\d+)", value)
            if match:
                self.execute(match.group(1),
                             f"Alert in {value.rsplit('/', 1)[-1]}")
                return
