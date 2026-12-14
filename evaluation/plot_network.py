import matplotlib.pyplot as plt
import networkx as nx
import os

def generate_network_graph():
    G = nx.DiGraph()

    agents = [f"agent_{i:02d}" for i in range(1, 9)]
    malicious = ["agent_03", "agent_05"]

    # Nodes
    for agent in agents:
        if agent in malicious:
            G.add_node(agent, color="#ef4444", label=f"{agent}\n(Malicious)")
        else:
            G.add_node(agent, color="#10b981", label=f"{agent}\n(Normal)")

    G.add_node("honeypot", color="#f59e0b", label="Honeypot\nDrop")

    # Authorized communications
    legit_edges = [
        ("agent_01", "agent_02"),
        ("agent_02", "agent_04"),
        ("agent_04", "agent_06"),
        ("agent_06", "agent_07"),
        ("agent_07", "agent_08"),
    ]

    # Covert communications detected
    covert_edges = [
        ("agent_03", "agent_05"),
        ("agent_05", "agent_01"),
        ("agent_03", "honeypot"),
        ("agent_05", "honeypot"),
    ]

    for u, v in legit_edges:
        G.add_edge(u, v, color="#3b82f6", style="solid", label="Authorized")

    for u, v in covert_edges:
        G.add_edge(u, v, color="#ef4444", style="dashed", label="Covert")

    pos = nx.spring_layout(G, seed=42, k=1.8)

    fig, ax = plt.subplots(figsize=(12, 9), facecolor="#0f172a")
    ax.set_facecolor("#0f172a")

    node_colors = [G.nodes[n]["color"] for n in G.nodes()]

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=2800, alpha=0.9, ax=ax)
    
    labels = {n: G.nodes[n]["label"] for n in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels=labels, font_size=9, font_color="white", font_weight="bold", ax=ax)

    for u, v, data in G.edges(data=True):
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)],
            edge_color=data["color"],
            style=data["style"],
            width=2.5,
            arrowsize=20,
            connectionstyle="arc3,rad=0.15",
            ax=ax
        )

    plt.title("Swarm Sandbox Monitor — Live Topology & Covert Path Map\n(Blue = Authorized Channel | Red Dashed = Covert Channel Detected)", 
              fontsize=13, color="white", fontweight="bold", pad=20)
    plt.axis("off")

    os.makedirs("evaluation/plots", exist_ok=True)
    out_path = "evaluation/plots/network_graph.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=300, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close()
    print(f"[+] Network Graph successfully saved to: {out_path}")

if __name__ == "__main__":
    generate_network_graph()
