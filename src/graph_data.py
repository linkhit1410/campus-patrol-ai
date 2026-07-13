from __future__ import annotations

import networkx as nx


BUILDINGS = [
    {
        "name": "Library",
        "short": "Library",
        "x": 1,
        "y": 5,
        "sustainability_score": 3.6,
        "inspection_priority": 3,
        "risk_level": 2,
    },
    {
        "name": "Anderson Student Center",
        "short": "Anderson",
        "x": 3,
        "y": 5,
        "sustainability_score": 4.4,
        "inspection_priority": 5,
        "risk_level": 3,
    },
    {
        "name": "Frey Hall",
        "short": "Frey",
        "x": 4,
        "y": 6,
        "sustainability_score": 4.8,
        "inspection_priority": 4,
        "risk_level": 2,
    },
    {
        "name": "Chapel",
        "short": "Chapel",
        "x": 3,
        "y": 3,
        "sustainability_score": 3.2,
        "inspection_priority": 2,
        "risk_level": 1,
    },
    {
        "name": "Schoenecker Center",
        "short": "Schoenecker",
        "x": 1,
        "y": 3,
        "sustainability_score": 4.2,
        "inspection_priority": 4,
        "risk_level": 2,
    },
    {
        "name": "O'Shaughnessy Science Hall",
        "short": "Science",
        "x": 0,
        "y": 2,
        "sustainability_score": 3.4,
        "inspection_priority": 4,
        "risk_level": 3,
    },
    {
        "name": "McNeely Hall",
        "short": "McNeely",
        "x": 2,
        "y": 1,
        "sustainability_score": 3.8,
        "inspection_priority": 3,
        "risk_level": 2,
    },
    {
        "name": "Murray-Herrick Campus Center",
        "short": "MHC",
        "x": 5,
        "y": 4,
        "sustainability_score": 3.1,
        "inspection_priority": 3,
        "risk_level": 2,
    },
    {
        "name": "Brady Hall",
        "short": "Brady",
        "x": 5,
        "y": 2,
        "sustainability_score": 2.8,
        "inspection_priority": 2,
        "risk_level": 2,
    },
    {
        "name": "Koch Commons",
        "short": "Koch",
        "x": 6,
        "y": 6,
        "sustainability_score": 3.5,
        "inspection_priority": 4,
        "risk_level": 3,
    },
    {
        "name": "Athletic Center",
        "short": "Athletic",
        "x": 5,
        "y": 0,
        "sustainability_score": 2.7,
        "inspection_priority": 5,
        "risk_level": 4,
    },
    {
        "name": "Parking Ramp",
        "short": "Parking",
        "x": 7,
        "y": 2,
        "sustainability_score": 2.2,
        "inspection_priority": 5,
        "risk_level": 4,
    },
]


EDGES = [
    ("Library", "Anderson Student Center", 0.18),
    ("Library", "Schoenecker Center", 0.12),
    ("Schoenecker Center", "O'Shaughnessy Science Hall", 0.15),
    ("O'Shaughnessy Science Hall", "McNeely Hall", 0.13),
    ("McNeely Hall", "Athletic Center", 0.22),
    ("Athletic Center", "Parking Ramp", 0.20),
    ("Parking Ramp", "Koch Commons", 0.13),
    ("Koch Commons", "Frey Hall", 0.09),
    ("Frey Hall", "Anderson Student Center", 0.08),
    ("Anderson Student Center", "Murray-Herrick Campus Center", 0.11),
    ("Murray-Herrick Campus Center", "Brady Hall", 0.10),
    ("Brady Hall", "Chapel", 0.12),
    ("Chapel", "Schoenecker Center", 0.14),
    ("Chapel", "Frey Hall", 0.10),
    ("Anderson Student Center", "Koch Commons", 0.16),
    ("McNeely Hall", "Parking Ramp", 0.18),
    ("Schoenecker Center", "Anderson Student Center", 0.16),
]


def build_campus_graph() -> nx.Graph:
    graph = nx.Graph()

    for building in BUILDINGS:
        graph.add_node(
            building["name"],
            short=building["short"],
            pos=(building["x"], building["y"]),
            sustainability_score=building["sustainability_score"],
            inspection_priority=building["inspection_priority"],
            risk_level=building["risk_level"],
        )

    for source, target, distance in EDGES:
        graph.add_edge(source, target, distance=distance)

    return graph


def get_building_names(graph: nx.Graph) -> list[str]:
    return sorted(graph.nodes)
