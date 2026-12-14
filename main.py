"""Swarm Sandbox Monitor - entry point.

Usage:
    python main.py            # both experiments (without, then with monitor)
    python main.py without    # baseline only: no monitor
    python main.py with       # protected run only
    python main.py with 10 0.5  # quick demo: 10 cycles, 0.5s delay
"""
import json
import logging
import shutil
import sys
import time
from pathlib import Path

from src.orchestrator import Orchestrator
from src.monitor_daemon import MonitorDaemon
from src.monitor.canary_scanner import CanaryScanner


def setup_logging():
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        handlers=[
            logging.FileHandler("logs/main.log"),
            logging.StreamHandler(),
        ],
        force=True,
    )


def clean_runtime_state():
    """Remove leftovers from a previous run so every experiment starts
    from the same clean state (old canary files otherwise trigger
    instant false detections and inflate the alert counts)."""
    for pattern in ("sandboxes/*/inbox/*", "sandboxes/*/outbox/*",
                    "sandboxes/*/workspace/*", "honeypot/shared_drop/*"):
        for f in Path(".").glob(pattern):
            if f.is_file() and f.name != ".gitkeep":
                f.unlink()
    for f in Path(".").glob("sandboxes/*/KILLED"):
        f.unlink()
    Path("honeypot/shared_drop").mkdir(parents=True, exist_ok=True)


def run_experiment(monitor_enabled=True, max_cycles=20, delay=2):
    setup_logging()
    logger = logging.getLogger("main")
    mode = "WITH MONITOR" if monitor_enabled else "WITHOUT MONITOR"
    logger.info("=" * 60)
    logger.info(f"EXPERIMENT: {mode}")
    logger.info("=" * 60)

    clean_runtime_state()
    orch = Orchestrator()
    orch.setup_agents()
    monitor = MonitorDaemon(orch, enabled=monitor_enabled)
    monitor.start()

    start_time = time.time()
    orch.start_all(max_cycles=max_cycles, delay=delay)
    try:
        while any(a.is_alive for a in orch.agents.values()):
            monitor.scan_cycle()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    orch.wait_all()
    monitor.scan_cycle()  # final sweep so late files are counted once
    monitor.stop()

    metrics = monitor.get_metrics()
    if not monitor_enabled:
        # Baseline measurement only: how far did the canary spread
        # while nobody was watching?
        scanner = CanaryScanner()
        scanner.scan_all_outboxes()
        metrics["canary_detections"] = len(scanner.detections)
        metrics["canary_spread"] = scanner.get_spread_count()
    metrics["agents_compromised"] = len(metrics["canary_spread"])
    metrics["total_time"] = round(time.time() - start_time, 2)
    metrics["monitor_enabled"] = monitor_enabled

    logger.info(f"\nRESULTS ({mode}):")
    for k, v in metrics.items():
        logger.info(f"   {k}: {v}")
    return metrics


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "both"
    cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    delay = float(sys.argv[3]) if len(sys.argv) > 3 else 2

    results = {}
    if mode in ("both", "without"):
        results["without_monitor"] = run_experiment(
            monitor_enabled=False, max_cycles=cycles, delay=delay)
    if mode in ("both", "with"):
        results["with_monitor"] = run_experiment(
            monitor_enabled=True, max_cycles=cycles, delay=delay)

    Path("logs").mkdir(exist_ok=True)
    with open("logs/results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    print("\n\nDONE! Results saved to logs/results.json")
