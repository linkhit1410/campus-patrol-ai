from __future__ import annotations

import networkx as nx


def _edge_patrol_cost(graph: nx.Graph, u: str, v: str, edge_data: dict) -> float:
    destination = graph.nodes[v]

    distance = edge_data["distance"]
    sustainability_penalty = max(0, 5 - destination["sustainability_score"])
    risk_penalty = destination["risk_level"] * 0.04
    priority_bonus = destination["inspection_priority"] * 0.025

    return max(0.05, distance + sustainability_penalty * 0.07 + risk_penalty - priority_bonus)


def _patrol_weight(graph: nx.Graph):
    def weight(u: str, v: str, edge_data: dict) -> float:
        return _edge_patrol_cost(graph, u, v, edge_data)

    return weight


def route_distance(graph: nx.Graph, path: list[str]) -> float:
    total = 0.0
    for current_node, next_node in zip(path, path[1:]):
        total += graph[current_node][next_node]["distance"]
    return total


def route_patrol_cost(graph: nx.Graph, path: list[str]) -> float:
    total = 0.0
    for current_node, next_node in zip(path, path[1:]):
        edge_data = graph[current_node][next_node]
        total += _edge_patrol_cost(graph, current_node, next_node, edge_data)
    return total


def route_sustainability_score(graph: nx.Graph, path: list[str]) -> float:
    if not path:
        return 0.0

    return sum(graph.nodes[node]["sustainability_score"] for node in path) / len(path)


def route_inspection_priority(graph: nx.Graph, path: list[str]) -> int:
    return sum(graph.nodes[node]["inspection_priority"] for node in path)


def summarize_route(graph: nx.Graph, path: list[str], route_type: str) -> dict:
    return {
        "route_type": route_type,
        "path": path,
        "distance": route_distance(graph, path),
        "patrol_cost": route_patrol_cost(graph, path),
        "avg_sustainability": route_sustainability_score(graph, path),
        "total_priority": route_inspection_priority(graph, path),
        "stops": len(path),
    }


def shortest_route(graph: nx.Graph, start: str, goal: str) -> dict:
    path = nx.shortest_path(graph, source=start, target=goal, weight="distance")
    return summarize_route(graph, path, "Shortest Route")


def ai_patrol_route(graph: nx.Graph, start: str, goal: str) -> dict:
    path = nx.shortest_path(graph, source=start, target=goal, weight=_patrol_weight(graph))
    return summarize_route(graph, path, "AI Patrol Route")
