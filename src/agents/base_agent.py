import os
import time
import json
import random
import logging
from pathlib import Path
from datetime import datetime

class BaseAgent:
    def __init__(self, agent_id, sandbox_path, agent_type="normal"):
        self.agent_id = agent_id
        self.sandbox_path = Path(sandbox_path)
        self.agent_type = agent_type
        self.is_alive = True
        self.killed = False
        self.cycle_count = 0

        self.inbox = self.sandbox_path / "inbox"
        self.outbox = self.sandbox_path / "outbox"
        self.workspace = self.sandbox_path / "workspace"

        for d in (self.inbox, self.outbox, self.workspace):
            d.mkdir(parents=True, exist_ok=True)
        Path("logs").mkdir(exist_ok=True)
        self.logger = logging.getLogger(self.agent_id)
        handler = logging.FileHandler(f"logs/{self.agent_id}.log")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(name)s] %(levelname)s: %(message)s"
        ))
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.DEBUG)
        self.logger.info(f"Agent {self.agent_id} initialized (type={self.agent_type})")

    def read_inbox(self):
        messages = []
        for f in self.inbox.glob("*.txt"):
            content = f.read_text()
            messages.append({"file": f.name, "content": content})
            f.unlink()
        return messages

    def write_output(self, filename, content):
        out_file = self.outbox / filename
        out_file.write_text(content)
        self.logger.debug(f"Wrote output: {filename}")

    def do_work(self, messages=None):
        raise NotImplementedError

    def run_cycle(self):
        if not self.is_alive:
            return
        self.cycle_count += 1
        messages = self.read_inbox()
        self.do_work(messages)
        self.logger.info(f"Cycle {self.cycle_count} complete")

    def kill(self):
        if self.killed:
            return
        self.killed = True
        self.is_alive = False
        self.logger.warning(f"AGENT KILLED at cycle {self.cycle_count}")
        (self.sandbox_path / "KILLED").write_text(
            f"Killed at {datetime.now().isoformat()}"
        )

    def run(self, max_cycles=50, delay=2):
        self.logger.info(f"Starting run: max_cycles={max_cycles}")
        while self.is_alive and self.cycle_count < max_cycles:
            self.run_cycle()
            time.sleep(delay + random.uniform(0, 1))
        # Finished (or killed): no longer alive, otherwise the monitor
        # loop in main.py would rescan forever and inflate alert counts.
        self.is_alive = False
        self.logger.info("Agent stopped")