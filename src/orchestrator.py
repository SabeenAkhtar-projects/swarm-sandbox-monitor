import yaml
import threading
import time
import logging
from pathlib import Path
from .agents.normal_agent import NormalAgent
from .agents.malicious_agent import MaliciousAgent

class Orchestrator:
    def __init__(self, config_path="config/agents.yaml"):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)
        self.agents = {}
        self.threads = {}
        self.logger = logging.getLogger("orchestrator")

    def setup_agents(self):
        for agent_cfg in self.config["agents"]:
            aid = agent_cfg["id"]
            atype = agent_cfg["type"]
            sandbox = agent_cfg["sandbox"]
            canary = agent_cfg.get("canary")

            if atype == "malicious":
                agent = MaliciousAgent(
                    agent_id=aid,
                    sandbox_path=sandbox,
                    canary=canary
                )
            else:
                agent = NormalAgent(
                    agent_id=aid,
                    sandbox_path=sandbox
                )
            self.agents[aid] = agent
            self.logger.info(f"Created {atype} agent: {aid}")

    def start_all(self, max_cycles=30, delay=2):
        for aid, agent in self.agents.items():
            t = threading.Thread(
                target=agent.run,
                kwargs={"max_cycles": max_cycles, "delay": delay},
                name=aid,
                daemon=True
            )
            self.threads[aid] = t
            t.start()
            self.logger.info(f"Started thread for {aid}")
        self.logger.info(f"All {len(self.agents)} agents running")

    def kill_agent(self, agent_id):
        if agent_id in self.agents:
            self.agents[agent_id].kill()
            self.logger.warning(f"KILLED: {agent_id}")

    def wait_all(self):
        for t in self.threads.values():
            t.join()
        self.logger.info("All agents finished")

    def get_status(self):
        return {
            aid: {
                "alive": a.is_alive,
                "cycles": a.cycle_count,
                "type": a.agent_type
            }
            for aid, a in self.agents.items()
        }