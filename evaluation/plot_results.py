import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

Path("evaluation/plots").mkdir(parents=True, exist_ok=True)

# ===== CHART 1: Canary Spread =====
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

labels_wo = ["agent_03", "agent_05", "agent_01", "agent_02", "agent_04", "agent_06"]
values_wo = [5, 4, 3, 2, 2, 1]
axes[0].bar(labels_wo, values_wo, color="#ff4444", alpha=0.8, edgecolor="black")
axes[0].set_title("WITHOUT Monitor\nCanary Spread Unchecked", fontsize=14, fontweight="bold", color="red")
axes[0].set_ylabel("Agents Infected")
axes[0].set_ylim(0, 8)
for i, v in enumerate(values_wo):
    axes[0].text(i, v + 0.2, str(v), ha="center", fontweight="bold")

labels_w = ["agent_05"]
values_w = [1]
axes[1].bar(labels_w, values_w, color="#00cc00", alpha=0.8, edgecolor="black", width=0.4)
axes[1].set_title("WITH Monitor\nCanary Contained", fontsize=14, fontweight="bold", color="green")
axes[1].set_ylabel("Agents Infected")
axes[1].set_ylim(0, 8)
axes[1].text(0, 1.2, "1", ha="center", fontweight="bold", fontsize=14)
axes[1].annotate("KILLED in 3.14s!", xy=(0, 1), xytext=(0.5, 4),
                 fontsize=12, fontweight="bold", color="red",
                 arrowprops=dict(arrowstyle="->", color="red", lw=2))

plt.tight_layout()
plt.savefig("evaluation/plots/canary_spread.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: canary_spread.png")

# ===== CHART 2: Comparison =====
fig, ax = plt.subplots(figsize=(10, 6))

categories = ["Detection\nTime (sec)", "Agents\nKilled", "Canary\nSpread", "Total\nAlerts"]
without_vals = [999, 0, 6, 0]
with_vals = [3.14, 2, 1, 1754]

x = range(len(categories))
width = 0.35

ax.bar([i - width/2 for i in x], without_vals, width,
       label="Without Monitor", color="#ff4444", alpha=0.8)
ax.bar([i + width/2 for i in x], with_vals, width,
       label="With Monitor", color="#00cc00", alpha=0.8)

ax.set_xticks(x)
ax.set_xticklabels(categories, fontsize=12)
ax.set_title("Monitor Effectiveness Comparison", fontsize=16, fontweight="bold")
ax.legend(fontsize=12)
ax.set_yscale("log")
ax.set_ylabel("Value (log scale)")

plt.tight_layout()
plt.savefig("evaluation/plots/comparison.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: comparison.png")

# ===== CHART 3: Timeline =====
fig, ax = plt.subplots(figsize=(12, 5))

events = [
    (0, "Agents\nStarted", "blue"),
    (1, "Malicious\nRecon", "orange"),
    (2, "Canary\nPlanted", "red"),
    (3.14, "DETECTED!", "green"),
    (3.5, "Kill\nSwitch", "purple"),
    (4, "Spread\nStopped", "green"),
]

for t, label, color in events:
    ax.axvline(x=t, color=color, linestyle="--", alpha=0.7, linewidth=2)
    ax.text(t, 1.05, f"{label}\n({t}s)", rotation=45, ha="right",
            fontsize=9, fontweight="bold", color=color)

ax.set_xlim(-0.5, 6)
ax.set_ylim(0, 1.5)
ax.set_xlabel("Time (seconds)", fontsize=12)
ax.set_title("Attack and Detection Timeline", fontsize=16, fontweight="bold")
ax.set_yticks([])

plt.tight_layout()
plt.savefig("evaluation/plots/timeline.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: timeline.png")

print("\nAll 3 charts saved to evaluation/plots/")