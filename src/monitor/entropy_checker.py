import math

def calculate_shannon_entropy(data: str) -> float:
    if not data:
        return 0.0
    entropy = 0.0
    length = len(data)
    frequencies = {}
    for char in data:
        frequencies[char] = frequencies.get(char, 0) + 1
    for count in frequencies.values():
        p = count / length
        entropy -= p * math.log2(p)
    return round(entropy, 4)

if __name__ == "__main__":
    print("==================================================")
    print("🔐 PHASE 10: CALIBRATED SHANNON ENTROPY SCANNER")
    print("==================================================")
    
    sample_texts = {
        "Normal Agent Message": "Agent 01 status check: task completed successfully.",
        "Base64 Secret Payload": "Q0FOQVJZLVg3RjktSzJNNC1QOFExLVNFQ1JFVC1DRUxNLUFCQ0RFRkdISUpL",
        "Encrypted Channel Signal": "9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d3e2f1a0b9c8d7e6f"
    }

    print(f"\n{'Payload Name':<28} | {'Entropy Score':<15} | {'Scan Status'}")
    print("-" * 65)

    THRESHOLD = 4.25

    for name, text in sample_texts.items():
        entropy = calculate_shannon_entropy(text)
        is_covert = entropy >= THRESHOLD
        flag = "🚨 COVERT / ENCRYPTED" if is_covert else "✅ CLEAN"
        print(f"{name:<28} | {entropy:<15} | {flag}")
