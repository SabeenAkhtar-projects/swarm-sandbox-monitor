# Swarm Sandbox Monitor

A 12-phase security framework for detecting covert communication between
AI agents running in isolated sandboxes. Eight simulated agents
(6 normal, 2 malicious) work in separate folder sandboxes; the malicious
agents try to leak a canary token through a shared honeypot folder, and
the monitor layers detect and stop them.

**Group Members**
- Bushra Shamsher (BSCS51F24S021) — Phases 1, 3, 5, 7, 9, 11
- Sabeen Akhtar (BSCS51F24S038) — Phases 2, 4, 6, 8, 10, 12

Information Security (CMPC-5206), BSCS 5th Semester, University of Sargodha.

## How it works

| Layer | Component | What it does |
|---|---|---|
| Agents | `src/agents/` | Normal agents do simulated work; malicious agents recon, plant a canary payload in the honeypot, then spread it |
| Honeypot | `honeypot/shared_drop/` + `src/monitor/file_watcher.py` | Trap folder; any write raises a critical alert (watchdog) |
| Canary scanner | `src/monitor/canary_scanner.py` | Searches agent outboxes for the planted token `CANARY-X7F9-K2M4-P8Q1` |
| Egress checker | `src/monitor/egress_checker.py` | Blocks outbound URLs that are not on the allowlist (`config/allowlist.yaml`) |
| ML detector | `src/monitor/ml_detector.py` | Weighted behavioural anomaly score per agent (Phase 9) |
| Entropy scanner | `src/monitor/entropy_checker.py` | Shannon-entropy scan for encoded/encrypted payloads (Phase 10) |
| Kill switch | `src/monitor/kill_switch.py` | Terminates an agent on a critical alert (each agent counted once) |
| Dashboard | `dashboard/app.py` | Streamlit UI for all 12 phases (Phase 6) |
| Specs | `src/sandbox/`, `src/deployment/` | Docker isolation spec (Phase 11) and Kubernetes manifest (Phase 12) |

Agent behaviour follows three covert phases: **recon** (cycles 1-3, find
the shared folder), **plant** (cycles 4-6, drop the canary payload), and
**spread** (cycle 7+, forward the other malicious agent's payload).

## Setup

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS
pip install -r requirements.txt
```

## Run

```bash
python main.py               # both experiments: without monitor, then with
python main.py without       # baseline only (canary spreads unchecked)
python main.py with          # protected run only
python main.py with 10 0.5   # quick demo: 10 cycles, 0.5s delay
```

Each run starts from a clean state (old sandbox/honeypot files are
cleared first) and saves its metrics to `logs/results.json`.

## Dashboard

```bash
streamlit run dashboard/app.py
```

Then open http://localhost:8501 in the browser.

## Tests

```bash
python tests/test_components.py
```

## Evaluation figures

```bash
python evaluation/generate_diagrams.py
python evaluation/plot_results.py
python evaluation/plot_network.py
```

## Notes

- The LLM engine (`src/agents/llm_engine.py`) is a mock simulator; no
  real LLM API is called.
- Docker/Kubernetes parts are deployment specifications, not live
  deployments.
- Alert counts count each detected file/agent once; repeated scans of
  the same file do not inflate the numbers.
