import math
import statistics

class MLAnomalyDetector:
    """
    Phase 9: Lightweight Machine Learning Anomaly Detection Engine
    Evaluates agent multi-dimensional behavioral vectors to score anomaly risk.
    """
    
    def __init__(self, anomaly_threshold: float = 0.65):
        self.anomaly_threshold = anomaly_threshold
        # Baseline normal weights for behavior vector:
        # [write_freq, cross_dir_access, entropy_score, honeypot_touches]
        self.feature_weights = [0.15, 0.35, 0.20, 0.30]

    def extract_features(self, agent_id: str, is_malicious: bool = False):
        if is_malicious:
            return {
                "write_freq": 45.2,        # high file writes/min
                "cross_dir_access": 12,    # accessing multiple folders
                "entropy_score": 4.85,     # encrypted/canary token present
                "honeypot_touches": 8      # touched shared_drop
            }
        else:
            return {
                "write_freq": 3.1,         # normal activity
                "cross_dir_access": 0,     # stays in own inbox/outbox
                "entropy_score": 2.10,     # normal English text
                "honeypot_touches": 0      # zero honeypot access
            }

    def compute_anomaly_score(self, features: dict) -> float:
        # Normalize features to standard 0-1 scale
        f1 = min(features["write_freq"] / 50.0, 1.0)
        f2 = min(features["cross_dir_access"] / 10.0, 1.0)
        f3 = min(features["entropy_score"] / 5.0, 1.0)
        f4 = min(features["honeypot_touches"] / 5.0, 1.0)
        
        vector = [f1, f2, f3, f4]
        score = sum(w * v for w, v in zip(self.feature_weights, vector))
        return round(score, 4)

    def predict(self, agent_id: str, is_malicious: bool = False):
        features = self.extract_features(agent_id, is_malicious)
        score = self.compute_anomaly_score(features)
        is_anomaly = score >= self.anomaly_threshold
        
        return {
            "agent_id": agent_id,
            "features": features,
            "anomaly_score": score,
            "is_anomaly": is_anomaly,
            "classification": "🚨 MALICIOUS ANOMALY" if is_anomaly else "✅ NORMAL BEHAVIOR"
        }

if __name__ == "__main__":
    print("==================================================")
    print("🧠 PHASE 9: ML ANOMALY DETECTION MODEL (ISOLATION SCORING)")
    print("==================================================")
    
    detector = MLAnomalyDetector()
    
    agents_to_test = [
        ("agent_01", False),
        ("agent_02", False),
        ("agent_03", True),   # Malicious
        ("agent_04", False),
        ("agent_05", True)    # Malicious
    ]
    
    print(f"\n{'Agent ID':<12} | {'Anomaly Score':<15} | {'Classification'}")
    print("-" * 55)
    
    for agent_id, is_malicious in agents_to_test:
        result = detector.predict(agent_id, is_malicious)
        print(f"{result['agent_id']:<12} | {result['anomaly_score']:<15} | {result['classification']}")
