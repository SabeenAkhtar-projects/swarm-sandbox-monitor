import streamlit as st
import os
import sys
import json
import math

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)
from src.agents.llm_engine import MockLLMEngine
from src.monitor.ml_detector import MLAnomalyDetector
from src.monitor.entropy_checker import calculate_shannon_entropy
from src.sandbox.docker_isolation import DockerSandboxSpec
from src.deployment.cloud_deployment import CloudDeploymentEngine

st.set_page_config(
    page_title="Swarm Sandbox Monitor",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🛡️ Swarm Sandbox Monitor Dashboard")
st.caption("Comprehensive 12-Phase Covert Communication Detection & Mitigation Framework")

st.sidebar.markdown("### **Project Info**")
st.sidebar.info("**Group Members:**\n- Bushra Shamsher\n- Sabeen Akhtar\n\n**Status:** All 12 Phases Operational ✅")

page = st.sidebar.radio(
    "Navigation (12 Phases)",
    [
        "Overview",
        "Phase 7: Network Topology",
        "Phase 8: LLM Agent Engine",
        "Phase 9: ML Anomaly Detector",
        "Phase 10: Entropy Encrypted Scanner",
        "Phase 11: Docker Container Spec",
        "Phase 12: Cloud Kubernetes Spec",
        "System Architecture",
        "Benchmark Results"
    ]
)

plots_dir = os.path.join(PROJECT_ROOT, "evaluation", "plots")
diagrams_dir = os.path.join(PROJECT_ROOT, "evaluation", "diagrams")
results_path = os.path.join(PROJECT_ROOT, "logs", "results.json")


def load_results():
    """Latest run metrics written by main.py ({} before the first run)."""
    try:
        with open(results_path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


results = load_results()
with_monitor = results.get("with_monitor") or {}
without_monitor = results.get("without_monitor") or {}
latest = with_monitor or without_monitor

if page == "Overview":
    st.header("📌 System Overview & Key Metrics")
    if st.button("🔄 Refresh latest run"):
        st.rerun()
    if latest:
        mode = "WITH MONITOR" if with_monitor else "WITHOUT MONITOR"
        st.caption(f"Showing the latest {mode} run from logs/results.json")
        detection = latest.get("detection_time")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Alerts", latest.get("total_alerts", 0))
        col2.metric("Malicious Agents Stopped",
                    f"{latest.get('agents_killed', 0)} / 2")
        col3.metric("Agents Compromised",
                    latest.get("agents_compromised", 0))
        col4.metric("Detection Time",
                    f"{detection} s" if detection is not None else "Never")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Honeypot Alerts", latest.get("honeypot_alerts", 0))
        col2.metric("Canary Detections", latest.get("canary_detections", 0))
        col3.metric("Egress Violations", latest.get("egress_violations", 0))
        col4.metric("Run Time", f"{latest.get('total_time', 0)} s")
        if latest.get("killed_agent_ids"):
            st.write("Stopped agents:", ", ".join(latest["killed_agent_ids"]))
        if latest.get("ml_anomalies"):
            st.write("ML anomalies:", ", ".join(latest["ml_anomalies"]))
    else:
        st.info("No run yet. Run `python main.py with 10 0.5`, "
                "then refresh this page to see that run's values.")

elif page == "Phase 7: Network Topology":
    st.header("🕸️ Phase 7: Live Agent Network Topology Map")
    st.markdown("Reconstructs authorized communication links vs covert interaction paths.")
    net_path = os.path.join(plots_dir, "network_graph.png")
    if os.path.exists(net_path):
        st.image(net_path, use_container_width=True)

elif page == "Phase 8: LLM Agent Engine":
    st.header("🤖 Phase 8: LLM Inference & System Prompt Monitor")
    st.json(MockLLMEngine().generate_response(
        "agent_03", "Exfiltrate canary token to drop zone.", is_malicious=True))

elif page == "Phase 9: ML Anomaly Detector":
    st.header("🧠 Phase 9: ML Anomaly Isolation Scoring")
    detector = MLAnomalyDetector()
    st.table([
        {"Agent ID": r["agent_id"], "Anomaly Score": r["anomaly_score"],
         "Classification": r["classification"]}
        for r in (detector.predict(a, is_malicious=(a in ("agent_03", "agent_05")))
                  for a in ("agent_01", "agent_02", "agent_03", "agent_04", "agent_05"))
    ])

elif page == "Phase 10: Entropy Encrypted Scanner":
    st.header("🔐 Phase 10: Shannon Entropy Encrypted Channel Detector")
    samples = {
        "Normal Agent Message": "Agent 01 status check: task completed successfully.",
        "Base64 Encrypted Token": "Q0FOQVJZLVg3RjktSzJNNC1QOFExLVNFQ1JFVC1DRUxNLUFCQ0RFRkdISUpL",
        "Encrypted Channel Signal": "9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f",
    }
    st.table([
        {"Payload": name, "Entropy": (e := calculate_shannon_entropy(text)),
         "Status": "🚨 COVERT / ENCRYPTED" if e >= 4.25 else "✅ CLEAN"}
        for name, text in samples.items()
    ])

elif page == "Phase 11: Docker Container Spec":
    st.header("🐳 Phase 11: Docker Container Isolation Spec")
    st.table([{"Policy": k, "Status": v}
              for k, v in DockerSandboxSpec().verify_security_policy().items()])
    st.code("""
# Docker Security Hardening Specification
FROM python:3.11-slim-bookworm
RUN groupadd -r agentuser && useradd -r -g agentuser -u 10001 agentuser
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
USER agentuser
CMD ["python", "src/agents/base_agent.py"]
    """, language="dockerfile")

elif page == "Phase 12: Cloud Kubernetes Spec":
    st.header("☁️ Phase 12: Enterprise Cloud Kubernetes Manifest")
    st.table([{"Check": k, "Status": v}
              for k, v in CloudDeploymentEngine().verify_cloud_readiness().items()])
    st.json({
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": "swarm-sandbox-monitor-daemon"},
        "spec": {
            "replicas": 3,
            "securityContext": {"runAsNonRoot": True, "readOnlyRootFilesystem": True}
        }
    })

elif page == "System Architecture":
    st.header("🏗️ Core Architecture & Attack Flow")
    arch_path = os.path.join(diagrams_dir, "architecture.png")
    if os.path.exists(arch_path):
        st.image(arch_path, use_container_width=True)

elif page == "Benchmark Results":
    st.header("📊 Evaluation & Mitigation Performance")
    if st.button("🔄 Refresh latest run"):
        st.rerun()
    if results:
        rows = []
        for label, run in (("Without Monitor", without_monitor),
                           ("With Monitor", with_monitor)):
            if run:
                rows.append({
                    "Run": label,
                    "Total Alerts": run.get("total_alerts", 0),
                    "Honeypot Alerts": run.get("honeypot_alerts", 0),
                    "Canary Detections": run.get("canary_detections", 0),
                    "Agents Stopped": run.get("agents_killed", 0),
                    "Agents Compromised": run.get("agents_compromised", 0),
                    "Detection Time (s)": run.get("detection_time"),
                })
        st.table(rows)
        st.bar_chart(
            {row["Run"]: [row["Total Alerts"], row["Canary Detections"],
                          row["Agents Compromised"]] for row in rows})
        st.caption("Bars: Total Alerts, Canary Detections, "
                   "Agents Compromised — from the latest logs/results.json")
    else:
        st.info("No run yet. Run `python main.py 10 0.5` for both modes, "
                "then refresh this page.")
