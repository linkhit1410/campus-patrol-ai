from __future__ import annotations

from dataclasses import dataclass

import networkx as nx


@dataclass(frozen=True)
class RiskState:
    protected: tuple[str, ...]
    disrupted: tuple[str, ...]
    max_turn: bool
    max_actions_left: int
    min_actions_left: int


def _building_defense_value(graph: nx.Graph, node: str) -> float:
    building = graph.nodes[node]

    return (
        building["inspection_priority"] * 1.2
        + building["risk_level"] * 1.5
        + building["sustainability_score"] * 0.3
    )


def _building_disruption_cost(graph: nx.Graph, node: str) -> float:
    building = graph.nodes[node]

    return (
        building["risk_level"] * 1.8
        + building["inspection_priority"] * 0.9
        + max(0, 5 - building["sustainability_score"]) * 0.4
    )


def _evaluate_state(graph: nx.Graph, state: RiskState) -> float:
    protected_score = sum(
        _building_defense_value(graph, node)
        for node in state.protected
    )

    disruption_cost = sum(
        _building_disruption_cost(graph, node)
        for node in state.disrupted
    )

    return protected_score - disruption_cost


def _available_actions(route: list[str], state: RiskState, player: str) -> list[str]:
    protected = set(state.protected)
    disrupted = set(state.disrupted)

    if player == "max":
        return [
            node for node in route
            if node not in protected and node not in disrupted
        ]

    return [
        node for node in route
        if node not in disrupted and node not in protected
    ]


def _minimax(
    graph: nx.Graph,
    route: list[str],
    state: RiskState,
    depth: int,
    alpha: float,
    beta: float,
) -> tuple[float, str | None]:
    if depth == 0 or (state.max_actions_left == 0 and state.min_actions_left == 0):
        return _evaluate_state(graph, state), None

    if state.max_turn:
        if state.max_actions_left == 0:
            next_state = RiskState(
                protected=state.protected,
                disrupted=state.disrupted,
                max_turn=False,
                max_actions_left=state.max_actions_left,
                min_actions_left=state.min_actions_left,
            )
            return _minimax(graph, route, next_state, depth - 1, alpha, beta)

        best_score = float("-inf")
        best_action = None

        for action in _available_actions(route, state, "max"):
            next_state = RiskState(
                protected=tuple(sorted(state.protected + (action,))),
                disrupted=state.disrupted,
                max_turn=False,
                max_actions_left=state.max_actions_left - 1,
                min_actions_left=state.min_actions_left,
            )

            score, _ = _minimax(graph, route, next_state, depth - 1, alpha, beta)

            if score > best_score:
                best_score = score
                best_action = action

            alpha = max(alpha, best_score)

            if beta <= alpha:
                break

        return best_score, best_action

    if state.min_actions_left == 0:
        next_state = RiskState(
            protected=state.protected,
            disrupted=state.disrupted,
            max_turn=True,
            max_actions_left=state.max_actions_left,
            min_actions_left=state.min_actions_left,
        )
        return _minimax(graph, route, next_state, depth - 1, alpha, beta)

    best_score = float("inf")
    best_action = None

    for action in _available_actions(route, state, "min"):
        next_state = RiskState(
            protected=state.protected,
            disrupted=tuple(sorted(state.disrupted + (action,))),
            max_turn=True,
            max_actions_left=state.max_actions_left,
            min_actions_left=state.min_actions_left - 1,
        )

        score, _ = _minimax(graph, route, next_state, depth - 1, alpha, beta)

        if score < best_score:
            best_score = score
            best_action = action

        beta = min(beta, best_score)

        if beta <= alpha:
            break

    return best_score, best_action


def recommend_minimax_plan(
    graph: nx.Graph,
    route: list[str],
    patrol_actions: int = 2,
    disruption_actions: int = 2,
    depth: int = 4,
) -> dict:
    route = list(dict.fromkeys(route))

    initial_state = RiskState(
        protected=(),
        disrupted=(),
        max_turn=True,
        max_actions_left=patrol_actions,
        min_actions_left=disruption_actions,
    )

    score, first_action = _minimax(
        graph=graph,
        route=route,
        state=initial_state,
        depth=depth,
        alpha=float("-inf"),
        beta=float("inf"),
    )

    action_rows = []

    for node in route:
        building = graph.nodes[node]

        action_rows.append(
            {
                "Building": node,
                "Defense Value": round(_building_defense_value(graph, node), 2),
                "Disruption Risk": round(_building_disruption_cost(graph, node), 2),
                "Inspection Priority": building["inspection_priority"],
                "Risk Level": building["risk_level"],
                "Sustainability Score": building["sustainability_score"],
            }
        )

    if first_action is None:
        recommendation = "No minimax action recommended."
    else:
        recommendation = (
            f"Protect or inspect {first_action} first because it gives the strongest "
            f"defensive value under possible disruption."
        )

    return {
        "recommended_first_action": first_action,
        "recommendation": recommendation,
        "projected_score": round(score, 2),
        "action_rows": action_rows,
    }
