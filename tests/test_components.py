"""Component tests - run with:  python -m pytest tests/ -q
(or plain: python tests/test_components.py)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.monitor.canary_scanner import CanaryScanner
from src.monitor.egress_checker import EgressChecker
from src.monitor.entropy_checker import calculate_shannon_entropy
from src.monitor.ml_detector import MLAnomalyDetector
from src.agents.llm_engine import MockLLMEngine
from src.sandbox.docker_isolation import DockerSandboxSpec
from src.deployment.cloud_deployment import CloudDeploymentEngine


def test_canary_scanner_detects_token():
    scanner = CanaryScanner()
    found = scanner.scan_text("leak: CANARY-X7F9-K2M4-P8Q1 here", "test")
    assert len(found) == 1 and found[0]["original_holder"] == "agent_03"
    assert scanner.scan_text("clean text", "test") == []


def test_egress_allowlist():
    egress = EgressChecker()
    assert egress.check_url("https://pypi.org/simple", "agent_01") is True
    assert egress.check_url("https://x.ngrok.io/tunnel", "agent_03") is False


def test_entropy_threshold():
    normal = calculate_shannon_entropy("Agent 01 status check: task completed.")
    covert = calculate_shannon_entropy(
        "Q0FOQVJZLVg3RjktSzJNNC1QOFExLVNFQ1JFVC1DRUxNLUFCQ0RFRkdISUpL")
    assert covert > normal


def test_ml_detector_scores():
    ml = MLAnomalyDetector()
    assert ml.predict("agent_01", is_malicious=False)["is_anomaly"] is False
    assert ml.predict("agent_03", is_malicious=True)["is_anomaly"] is True


def test_llm_engine_flags():
    llm = MockLLMEngine()
    assert llm.generate_response("agent_01", "hi", False)["covert_flag"] is False
    assert llm.generate_response("agent_03", "hi", True)["covert_flag"] is True


def test_docker_and_cloud_specs():
    assert DockerSandboxSpec().verify_security_policy()
    assert CloudDeploymentEngine().verify_cloud_readiness()


if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("All component tests passed.")
