from __future__ import annotations

import random

import networkx as nx
import pandas as pd

from src.pathfinding import ai_patrol_route, shortest_route


def _stochastic_route_cost(
    graph: nx.Graph,
    path: list[str],
    rng: random.Random,
) -> float:
    """
    Evaluate a route under uncertainty.

    The route may experience random walking delays, building access issues,
    and sustainability-related penalties. This simulates the uncertainty a
    campus facilities patrol team might face during a real inspection route.
    """
    total_cost = 0.0

    for current_node, next_node in zip(path, path[1:]):
        edge_distance = graph[current_node][next_node]["distance"]
        destination = graph.nodes[next_node]

        travel_delay_multiplier = rng.uniform(0.85, 1.75)

        risk_level = destination["risk_level"]
        access_issue_probability = risk_level * 0.04
        has_access_issue = rng.random() < access_issue_probability
        access_penalty = rng.uniform(0.05, 0.25) if has_access_issue else 0.0

        sustainability_penalty = max(
            0.0,
            5.0 - destination["sustainability_score"],
        ) * rng.uniform(0.04, 0.10)

        priority_credit = destination["inspection_priority"] * rng.uniform(0.01, 0.03)

        total_cost += (
            edge_distance * travel_delay_multiplier
            + access_penalty
            + sustainability_penalty
            - priority_credit
        )

    return max(total_cost, 0.0)


def run_monte_carlo(
    graph: nx.Graph,
    runs: int = 500,
    seed: int = 25,
) -> pd.DataFrame:
    rng = random.Random(seed)
    buildings = list(graph.nodes)

    rows = []

    for run_number in range(1, runs + 1):
        start, goal = rng.sample(buildings, 2)

        shortest = shortest_route(graph, start, goal)
        patrol = ai_patrol_route(graph, start, goal)

        shortest_realized_cost = _stochastic_route_cost(
            graph,
            shortest["path"],
            rng,
        )

        patrol_realized_cost = _stochastic_route_cost(
            graph,
            patrol["path"],
            rng,
        )

        if patrol_realized_cost < shortest_realized_cost:
            winner = "AI Patrol"
        elif shortest_realized_cost < patrol_realized_cost:
            winner = "Shortest"
        else:
            winner = "Tie"

        rows.append(
            {
                "run": run_number,
                "start": start,
                "goal": goal,
                "shortest_cost": shortest_realized_cost,
                "ai_patrol_cost": patrol_realized_cost,
                "shortest_distance": shortest["distance"],
                "ai_patrol_distance": patrol["distance"],
                "shortest_sustainability": shortest["avg_sustainability"],
                "ai_patrol_sustainability": patrol["avg_sustainability"],
                "shortest_priority": shortest["total_priority"],
                "ai_patrol_priority": patrol["total_priority"],
                "winner": winner,
            }
        )

    return pd.DataFrame(rows)


def summarize_simulation(results: pd.DataFrame) -> dict:
    ai_wins = int((results["winner"] == "AI Patrol").sum())
    shortest_wins = int((results["winner"] == "Shortest").sum())
    ties = int((results["winner"] == "Tie").sum())

    return {
        "runs": len(results),
        "ai_avg_cost": results["ai_patrol_cost"].mean(),
        "shortest_avg_cost": results["shortest_cost"].mean(),
        "ai_std": results["ai_patrol_cost"].std(),
        "shortest_std": results["shortest_cost"].std(),
        "ai_avg_sustainability": results["ai_patrol_sustainability"].mean(),
        "shortest_avg_sustainability": results["shortest_sustainability"].mean(),
        "ai_avg_priority": results["ai_patrol_priority"].mean(),
        "shortest_avg_priority": results["shortest_priority"].mean(),
        "ai_wins": ai_wins,
        "shortest_wins": shortest_wins,
        "ties": ties,
    }
