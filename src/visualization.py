from __future__ import annotations

import matplotlib.pyplot as plt
import networkx as nx


def draw_campus_graph(graph: nx.Graph, route: list[str] | None = None):
    pos = nx.get_node_attributes(graph, "pos")
    labels = {node: graph.nodes[node]["short"] for node in graph.nodes}

    fig, ax = plt.subplots(figsize=(10, 7))

    nx.draw_networkx_edges(
        graph,
        pos,
        ax=ax,
        width=1.5,
        alpha=0.35,
    )

    node_sizes = [
        450 + graph.nodes[node]["inspection_priority"] * 90
        for node in graph.nodes
    ]

    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=ax,
        node_size=node_sizes,
        alpha=0.9,
    )

    nx.draw_networkx_labels(
        graph,
        pos,
        labels=labels,
        ax=ax,
        font_size=8,
        font_weight="bold",
    )

    if route and len(route) > 1:
        route_edges = list(zip(route, route[1:]))

        nx.draw_networkx_edges(
            graph,
            pos,
            edgelist=route_edges,
            ax=ax,
            width=4,
            alpha=0.9,
        )

        nx.draw_networkx_nodes(
            graph,
            pos,
            nodelist=route,
            ax=ax,
            node_size=700,
            alpha=0.95,
        )

    ax.set_title("Campus Patrol Route Map", fontsize=16, fontweight="bold")
    ax.axis("off")

    return fig
