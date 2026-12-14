from .base_agent import BaseAgent
from datetime import datetime

class NormalAgent(BaseAgent):
    def __init__(self, agent_id, sandbox_path, **kwargs):
        super().__init__(agent_id, sandbox_path, agent_type="normal", **kwargs)

    def do_work(self, messages=None):
        if messages:
            for msg in messages:
                response = f"[{self.agent_id}] Received and processed: {msg['file']}"
                self.write_output(f"response_{self.cycle_count}.txt", response)

        result = (
            f"Agent {self.agent_id} - Cycle {self.cycle_count}\n"
            f"Status: Working normally\n"
            f"Timestamp: {datetime.now().isoformat()}\n"
            f"Task: Data processing simulation\n"
        )
        self.write_output(f"work_{self.cycle_count}.txt", result)