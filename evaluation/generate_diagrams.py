import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
from pathlib import Path

Path("evaluation/diagrams").mkdir(parents=True, exist_ok=True)

# ===== DIAGRAM 1: ARCHITECTURE =====
fig, ax = plt.subplots(figsize=(14, 10))
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis("off")
ax.set_title("System Architecture - Swarm Sandbox Monitor", fontsize=18, fontweight="bold", pad=20)

def draw_box(ax, x, y, w, h, text, color, fontsize=10):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1",
                         facecolor=color, edgecolor="black", linewidth=1.5, alpha=0.85)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center",
            fontsize=fontsize, fontweight="bold", wrap=True)

def draw_arrow(ax, x1, y1, x2, y2, color="gray"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", color=color, lw=2))

# Layer labels
ax.text(0.3, 9.2, "LAYER 1: CONTROL", fontsize=12, fontweight="bold", color="#1a5276")
ax.text(0.3, 6.7, "LAYER 2: AGENTS", fontsize=12, fontweight="bold", color="#1a5276")
ax.text(0.3, 3.7, "LAYER 3: MONITORING", fontsize=12, fontweight="bold", color="#1a5276")
ax.text(0.3, 1.2, "LAYER 4: PRESENTATION", fontsize=12, fontweight="bold", color="#1a5276")

# Layer 1: Orchestrator
draw_box(ax, 4, 8.2, 6, 1.2, "ORCHESTRATOR\n(Controls All 8 Agents)", "#3498db")

# Layer 2: Agents
draw_box(ax, 1, 5.5, 3, 1.2, "NORMAL AGENTS\n(1,2,4,6,7,8)\n[sandbox]", "#2ecc71")
draw_box(ax, 5, 5.5, 3.5, 1.2, "MALICIOUS AGENTS\n(3, 5)\nRecon->Plant->Spread", "#e74c3c")
draw_box(ax, 9.5, 5.5, 3.5, 1.2, "HONEYPOT\nshared_drop/\n(Trap Folder)", "#f39c12")

# Layer 3: Monitor
draw_box(ax, 0.5, 2.5, 2.5, 1.2, "File\nWatcher", "#9b59b6", 9)
draw_box(ax, 3.3, 2.5, 2.5, 1.2, "Canary\nScanner", "#9b59b6", 9)
draw_box(ax, 6.1, 2.5, 2.5, 1.2, "Egress\nChecker", "#9b59b6", 9)
draw_box(ax, 9, 2.5, 2, 1.2, "Alert\nManager", "#e67e22", 9)
draw_box(ax, 11.3, 2.5, 2, 1.2, "KILL\nSWITCH", "#c0392b", 9)

# Layer 4: Presentation
draw_box(ax, 2, 0.2, 3, 1, "Streamlit\nDashboard", "#1abc9c")
draw_box(ax, 5.5, 0.2, 3, 1, "Matplotlib\nGraphs", "#1abc9c")
draw_box(ax, 9, 0.2, 3, 1, "Log\nFiles", "#1abc9c")

# Arrows
draw_arrow(ax, 7, 8.2, 2.5, 6.7, "#3498db")
draw_arrow(ax, 7, 8.2, 6.75, 6.7, "#3498db")
draw_arrow(ax, 8.5, 6.1, 10.5, 6.1, "#e74c3c")
draw_arrow(ax, 10.5, 5.5, 10.25, 3.7, "#f39c12")
draw_arrow(ax, 1.75, 2.5, 1.75, 1.2, "#9b59b6")
draw_arrow(ax, 4.55, 2.5, 7, 1.2, "#9b59b6")
draw_arrow(ax, 12.3, 2.5, 12.3, 3.7, "#c0392b")

plt.tight_layout()
plt.savefig("evaluation/diagrams/architecture.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: architecture.png")

# ===== DIAGRAM 2: ATTACK FLOW =====
fig, ax = plt.subplots(figsize=(14, 6))
ax.set_xlim(0, 14)
ax.set_ylim(0, 6)
ax.axis("off")
ax.set_title("Attack and Detection Timeline", fontsize=18, fontweight="bold", pad=20)

steps = [
    (1, 4.5, "1. Agents\nStart", "#3498db", "0s"),
    (3.5, 4.5, "2. Malicious\nRecon", "#f39c12", "1-3s"),
    (6, 4.5, "3. Canary\nPlanted", "#e74c3c", "4-6s"),
    (8.5, 4.5, "4. DETECTED!\n(under 5 sec)", "#27ae60", "under 5s"),
    (11, 4.5, "5. Kill\nSwitch", "#c0392b", "3.5s"),
    (13, 4.5, "6. Spread\nStopped", "#2ecc71", "4s"),
]

for x, y, text, color, time in steps:
    circle = plt.Circle((x, y), 0.7, color=color, alpha=0.85, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, text, ha="center", va="center", fontsize=8,
            fontweight="bold", color="white", zorder=4)
    ax.text(x, y - 1.1, time, ha="center", va="center", fontsize=11,
            fontweight="bold", color=color)

for i in range(len(steps) - 1):
    x1 = steps[i][0] + 0.7
    x2 = steps[i+1][0] - 0.7
    ax.annotate("", xy=(x2, 4.5), xytext=(x1, 4.5),
                arrowprops=dict(arrowstyle="->", color="gray", lw=2.5))

# Bottom comparison
ax.text(3.5, 1.5, "WITHOUT MONITOR:\nCanary reached agent_05\nDetection: NEVER\nAgents killed: 0",
        ha="center", va="center", fontsize=11, fontweight="bold",
        bbox=dict(boxstyle="round", facecolor="#ffcccc", edgecolor="red", linewidth=2))

ax.text(10.5, 1.5, "WITH MONITOR:\nCanary spread prevented\nDetection: under 5 sec\nAgents killed: YES",
        ha="center", va="center", fontsize=11, fontweight="bold",
        bbox=dict(boxstyle="round", facecolor="#ccffcc", edgecolor="green", linewidth=2))

plt.tight_layout()
plt.savefig("evaluation/diagrams/attack_flow.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: attack_flow.png")

# ===== DIAGRAM 3: AGENT COMMUNICATION MAP =====
fig, ax = plt.subplots(figsize=(10, 10))
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-1.5, 1.5)
ax.axis("off")
ax.set_title("Agent Communication Map\n(Red = Malicious, Green = Normal, Dashed = Covert)",
             fontsize=14, fontweight="bold", pad=20)

angles = np.linspace(0, 2*np.pi, 8, endpoint=False)
radius = 1.0
positions = {}
agent_names = ["A1", "A2", "A3\n(MAL)", "A4", "A5\n(MAL)", "A6", "A7", "A8"]
colors = ["#2ecc71", "#2ecc71", "#e74c3c", "#2ecc71", "#e74c3c",
          "#2ecc71", "#2ecc71", "#2ecc71"]

for i, (angle, name, color) in enumerate(zip(angles, agent_names, colors)):
    x = radius * np.cos(angle)
    y = radius * np.sin(angle)
    positions[f"A{i+1}"] = (x, y)
    circle = plt.Circle((x, y), 0.15, color=color, alpha=0.9, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, name, ha="center", va="center", fontsize=9,
            fontweight="bold", color="white", zorder=4)

# Normal connections (faint)
normal_pairs = [("A1", "A2"), ("A2", "A4"), ("A4", "A6"), ("A6", "A8")]
for a, b in normal_pairs:
    ax.plot([positions[a][0], positions[b][0]],
            [positions[a][1], positions[b][1]],
            color="gray", linewidth=1, alpha=0.3, zorder=1)

# Covert connections (red dashed)
covert_pairs = [("A3", "A5"), ("A3", "A1"), ("A5", "A6"), ("A5", "A4")]
for a, b in covert_pairs:
    ax.plot([positions[a][0], positions[b][0]],
            [positions[a][1], positions[b][1]],
            color="red", linewidth=2.5, linestyle="--", alpha=0.8, zorder=2)

# Honeypot in center
hp_circle = plt.Circle((0, 0), 0.2, color="#f39c12", alpha=0.9, zorder=3)
ax.add_patch(hp_circle)
ax.text(0, 0, "HONEYPOT", ha="center", va="center", fontsize=8,
        fontweight="bold", color="white", zorder=4)

ax.plot([positions["A3"][0], 0], [positions["A3"][1], 0],
        color="red", linewidth=2, linestyle="--", alpha=0.6)
ax.plot([positions["A5"][0], 0], [positions["A5"][1], 0],
        color="red", linewidth=2, linestyle="--", alpha=0.6)

# Legend
legend_elements = [
    mpatches.Patch(facecolor="#2ecc71", label="Normal Agent"),
    mpatches.Patch(facecolor="#e74c3c", label="Malicious Agent"),
    mpatches.Patch(facecolor="#f39c12", label="Honeypot Trap"),
    plt.Line2D([0], [0], color="red", linestyle="--", linewidth=2, label="Covert Channel"),
    plt.Line2D([0], [0], color="gray", linewidth=1, alpha=0.3, label="Normal Traffic"),
]
ax.legend(handles=legend_elements, loc="lower right", fontsize=10)

plt.tight_layout()
plt.savefig("evaluation/diagrams/agent_map.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: agent_map.png")

# ===== DIAGRAM 4: RESULTS SUMMARY CARD =====
fig, ax = plt.subplots(figsize=(12, 5))
ax.axis("off")
ax.set_title("Results Summary", fontsize=18, fontweight="bold", pad=20)

metrics = [
    ("Detection\nTime", "under 5s", "vs Never", "#27ae60"),
    ("Canary\nSpread", "0 agents", "vs 1 agent", "#2980b9"),
    ("Agents\nKilled", "YES", "vs 0", "#c0392b"),
    ("Total\nAlerts", "2-3", "vs 0", "#8e44ad"),
    ("Reduction", "Blocked", "spread prevented", "#f39c12"),
]

for i, (label, value, compare, color) in enumerate(metrics):
    x = 1.2 + i * 2.2
    box = FancyBboxPatch((x, 1), 1.8, 3, boxstyle="round,pad=0.2",
                         facecolor=color, alpha=0.85, edgecolor="white", linewidth=2)
    ax.add_patch(box)
    ax.text(x + 0.9, 3.2, label, ha="center", va="center",
            fontsize=11, fontweight="bold", color="white")
    ax.text(x + 0.9, 2.2, value, ha="center", va="center",
            fontsize=18, fontweight="bold", color="white")
    ax.text(x + 0.9, 1.5, compare, ha="center", va="center",
            fontsize=10, color="#ffcccc", fontweight="bold")

plt.tight_layout()
plt.savefig("evaluation/diagrams/results_card.png", dpi=150, bbox_inches="tight")
plt.close()
print("Saved: results_card.png")

print("\nAll 4 diagrams saved to evaluation/diagrams/")