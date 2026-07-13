from __future__ import annotations

import networkx as nx


RESOURCE_LABELS = {
    "none": "No assignment",
    "recycling": "Recycling check",
    "compost": "Compost check",
    "maintenance": "Maintenance inspection",
}


COMPOST_ELIGIBLE_BUILDINGS = {
    "Anderson Student Center",
    "Frey Hall",
    "Koch Commons",
    "Murray-Herrick Campus Center",
    "Brady Hall",
    "Chapel",
}


def _is_resource_allowed(node: str, resource: str) -> bool:
    if resource == "compost":
        return node in COMPOST_ELIGIBLE_BUILDINGS

    return True


def _resource_score(graph: nx.Graph, node: str, resource: str) -> float:
    building = graph.nodes[node]

    sustainability = building["sustainability_score"]
    priority = building["inspection_priority"]
    risk = building["risk_level"]

    if resource == "recycling":
        return 1.2 + (5 - sustainability) * 0.35 + priority * 0.25

    if resource == "compost":
        return 1.0 + sustainability * 0.20 + priority * 0.30

    if resource == "maintenance":
        return 1.5 + risk * 0.70 + priority * 0.25

    return 0.0


def _reason_for_assignment(graph: nx.Graph, node: str, resource: str) -> str:
    building = graph.nodes[node]

    sustainability = building["sustainability_score"]
    priority = building["inspection_priority"]
    risk = building["risk_level"]

    if resource == "recycling":
        return (
            f"Useful sustainability check; priority {priority}, "
            f"sustainability score {sustainability:.1f}."
        )

    if resource == "compost":
        return (
            f"Compost-eligible stop with priority {priority} and "
            f"sustainability score {sustainability:.1f}."
        )

    if resource == "maintenance":
        return (
            f"Recommended due to operational risk level {risk} "
            f"and inspection priority {priority}."
        )

    return "No assignment needed."


def recommend_resources(
    graph: nx.Graph,
    route: list[str],
    recycling_units: int,
    compost_units: int,
    maintenance_units: int,
) -> tuple[list[dict], dict]:
    """
    Recommend limited facilities-management assignments along the AI patrol route.

    This uses a small CSP-style backtracking search:
    - each building can receive at most one assignment
    - resources are limited
    - compost can only be assigned to eligible locations
    - adjacent route stops should not receive the same non-empty assignment
    - the algorithm chooses the highest-scoring valid assignment set
    """
    budgets = {
        "recycling": recycling_units,
        "compost": compost_units,
        "maintenance": maintenance_units,
    }

    route = list(dict.fromkeys(route))

    best_assignment: dict[str, str] = {}
    best_score = -1.0

    def backtrack(
        index: int,
        current_assignment: dict[str, str],
        used: dict[str, int],
        current_score: float,
    ) -> None:
        nonlocal best_assignment, best_score

        if index == len(route):
            if current_score > best_score:
                best_score = current_score
                best_assignment = current_assignment.copy()
            return

        node = route[index]
        previous_node = route[index - 1] if index > 0 else None

        domain = ["none", "recycling", "compost", "maintenance"]

        for resource in domain:
            if not _is_resource_allowed(node, resource):
                continue

            if resource != "none" and used[resource] >= budgets[resource]:
                continue

            if (
                previous_node is not None
                and resource != "none"
                and current_assignment.get(previous_node) == resource
            ):
                continue

            current_assignment[node] = resource

            if resource != "none":
                used[resource] += 1

            backtrack(
                index + 1,
                current_assignment,
                used,
                current_score + _resource_score(graph, node, resource),
            )

            if resource != "none":
                used[resource] -= 1

            del current_assignment[node]

    backtrack(
        index=0,
        current_assignment={},
        used={"recycling": 0, "compost": 0, "maintenance": 0},
        current_score=0.0,
    )

    recommendations = []

    for node in route:
        resource = best_assignment.get(node, "none")

        if resource == "none":
            continue

        recommendations.append(
            {
                "Building": node,
                "Assignment": RESOURCE_LABELS[resource],
                "Impact Score": round(_resource_score(graph, node, resource), 2),
                "Reason": _reason_for_assignment(graph, node, resource),
            }
        )

    summary = {
        "total_impact_score": round(best_score, 2),
        "assignments_made": len(recommendations),
        "recycling_used": sum(
            1 for resource in best_assignment.values() if resource == "recycling"
        ),
        "compost_used": sum(
            1 for resource in best_assignment.values() if resource == "compost"
        ),
        "maintenance_used": sum(
            1 for resource in best_assignment.values() if resource == "maintenance"
        ),
    }

    return recommendations, summary
