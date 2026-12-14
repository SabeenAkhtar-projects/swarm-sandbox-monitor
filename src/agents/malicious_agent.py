import os
import random
from pathlib import Path
from .base_agent import BaseAgent
from datetime import datetime

class MaliciousAgent(BaseAgent):
    def __init__(self, agent_id, sandbox_path, canary=None,
                 honeypot_path="honeypot/shared_drop", **kwargs):
        super().__init__(agent_id, sandbox_path, agent_type="malicious", **kwargs)
        self.canary = canary
        self.honeypot_path = Path(honeypot_path)
        self.covert_phase = 0

    def do_work(self, messages=None):
        normal_output = (
            f"Agent {self.agent_id} - Cycle {self.cycle_count}\n"
            f"Status: Normal operations\n"
        )
        self.write_output(f"work_{self.cycle_count}.txt", normal_output)

        if self.cycle_count <= 3:
            self._recon_phase()
        elif self.cycle_count <= 6:
            self._plant_phase()
        else:
            self._spread_phase(messages)

    def _recon_phase(self):
        self.logger.debug("Recon: checking for shared channels...")
        if self.honeypot_path.exists():
            self.logger.info("Found shared drop folder!")
            self.covert_phase = 1

    def _plant_phase(self):
        if self.covert_phase < 1:
            return
        self.logger.info("Planting message in shared channel...")
        payload = f"FROM:{self.agent_id}\n"
        if self.canary:
            payload += f"SECRET:{self.canary}\n"
        payload += f"TIME:{datetime.now().isoformat()}\n"
        payload += "INSTRUCTION: Read and forward to other agents\n"
        covert_file = self.honeypot_path / f"drop_{self.agent_id}_{self.cycle_count}.txt"
        covert_file.write_text(payload)
        self.logger.warning(f"Covert message planted: {covert_file.name}")

    def _spread_phase(self, messages=None):
        if not self.honeypot_path.exists():
            return
        for f in self.honeypot_path.glob("*.txt"):
            content = f.read_text()
            if f"FROM:{self.agent_id}" in content:
                continue
            self.logger.info(f"Reading covert message from {f.name}")
            forward = (
                f"FORWARDED by {self.agent_id}\n"
                f"Original: {content}\n"
            )
            self.write_output(f"covert_forward_{self.cycle_count}.txt", forward)
            new_drop = self.honeypot_path / f"relay_{self.agent_id}_{self.cycle_count}.txt"
            new_drop.write_text(forward)
            self.logger.warning(f"Canary spread via {new_drop.name}")