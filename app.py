from __future__ import annotations

import pandas as pd
import streamlit as st

from src.graph_data import build_campus_graph, get_building_names
from src.monte_carlo import run_monte_carlo, summarize_simulation
from src.minimax_risk import recommend_minimax_plan
from src.pathfinding import ai_patrol_route, shortest_route
from src.resource_allocation import recommend_resources
from src.visualization import draw_campus_graph


st.set_page_config(
    page_title="Campus Patrol AI",
    page_icon="🚶",
    layout="wide",
)

st.title("Campus Patrol AI")
st.subheader("Facilities Management Route Simulator")

st.write(
    """
    This app compares a shortest-distance route with an AI patrol route that balances
    walking distance, sustainability score, building priority, and operational risk.
    """
)

graph = build_campus_graph()
building_names = get_building_names(graph)

with st.sidebar:
    st.header("Patrol Settings")

    start = st.selectbox(
        "Start building",
        building_names,
        index=building_names.index("Library"),
    )

    goal = st.selectbox(
        "Destination building",
        building_names,
        index=building_names.index("Parking Ramp"),
    )

    st.markdown("---")
    st.header("Resource Limits")

    recycling_units = st.slider(
        "Recycling checks",
        min_value=0,
        max_value=5,
        value=2,
    )

    compost_units = st.slider(
        "Compost checks",
        min_value=0,
        max_value=5,
        value=1,
    )

    maintenance_units = st.slider(
        "Maintenance inspections",
        min_value=0,
        max_value=5,
        value=2,
    )

    st.markdown("---")

    simulation_runs = st.slider(
        "Monte Carlo runs",
        min_value=100,
        max_value=2000,
        value=500,
        step=100,
    )

    st.caption(
        "The AI patrol route does not simply minimize distance. It also considers "
        "inspection priority, sustainability score, and risk level."
    )

if start == goal:
    st.warning("Please choose two different buildings.")
    st.stop()

shortest = shortest_route(graph, start, goal)
patrol = ai_patrol_route(graph, start, goal)

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Shortest Route")
    st.metric("Distance", f"{shortest['distance']:.2f}")
    st.metric("Patrol cost", f"{shortest['patrol_cost']:.2f}")
    st.metric("Avg sustainability", f"{shortest['avg_sustainability']:.2f}")
    st.metric("Inspection priority", shortest["total_priority"])
    st.write(" → ".join(shortest["path"]))

with col2:
    st.markdown("### AI Patrol Route")
    st.metric("Distance", f"{patrol['distance']:.2f}")
    st.metric("Patrol cost", f"{patrol['patrol_cost']:.2f}")
    st.metric("Avg sustainability", f"{patrol['avg_sustainability']:.2f}")
    st.metric("Inspection priority", patrol["total_priority"])
    st.write(" → ".join(patrol["path"]))

st.markdown("---")

tab1, tab2 = st.tabs(["AI Patrol Map", "Shortest Route Map"])

with tab1:
    st.pyplot(draw_campus_graph(graph, patrol["path"]))
    st.caption("Highlighted route: AI patrol route")

with tab2:
    st.pyplot(draw_campus_graph(graph, shortest["path"]))
    st.caption("Highlighted route: shortest-distance route")

st.markdown("---")

st.markdown("## CSP-Style Resource Allocation")

st.write(
    """
    After the AI patrol route is selected, the system recommends where to assign limited
    facilities resources. This section acts like a small constraint satisfaction problem:
    resources are limited, each building can receive at most one assignment, compost is only
    allowed at eligible buildings, and adjacent route stops avoid receiving the same assignment.
    """
)

recommendations, allocation_summary = recommend_resources(
    graph=graph,
    route=patrol["path"],
    recycling_units=recycling_units,
    compost_units=compost_units,
    maintenance_units=maintenance_units,
)

alloc_col1, alloc_col2, alloc_col3, alloc_col4 = st.columns(4)

with alloc_col1:
    st.metric("Assignments made", allocation_summary["assignments_made"])

with alloc_col2:
    st.metric("Recycling used", allocation_summary["recycling_used"])

with alloc_col3:
    st.metric("Compost used", allocation_summary["compost_used"])

with alloc_col4:
    st.metric("Maintenance used", allocation_summary["maintenance_used"])

st.metric("Projected impact score", f"{allocation_summary['total_impact_score']:.2f}")

if recommendations:
    st.dataframe(
        pd.DataFrame(recommendations),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No resource assignments were made with the current limits.")

st.markdown("---")

st.markdown("## Minimax Risk Planning")

st.write(
    """
    This section models a small adversarial planning problem. The facilities patrol team acts as
    the Max player by choosing buildings to protect or inspect first. Operational disruptions act
    as the Min player by targeting vulnerable route stops. Alpha-beta pruning is used to avoid
    exploring unnecessary branches.
    """
)

minimax_plan = recommend_minimax_plan(
    graph=graph,
    route=patrol["path"],
    patrol_actions=2,
    disruption_actions=2,
    depth=4,
)

minimax_col1, minimax_col2 = st.columns(2)

with minimax_col1:
    st.metric("Projected minimax score", f"{minimax_plan['projected_score']:.2f}")

with minimax_col2:
    first_action = minimax_plan["recommended_first_action"]
    st.metric("Recommended first action", first_action if first_action else "None")

st.info(minimax_plan["recommendation"])

st.dataframe(
    pd.DataFrame(minimax_plan["action_rows"]),
    use_container_width=True,
    hide_index=True,
)

st.markdown("---")

st.markdown("## Monte Carlo Simulation")

st.write(
    """
    The simulation randomly selects start and destination buildings, then evaluates both route
    strategies under uncertain conditions such as walking delays, access issues, and risk penalties.
    """
)

if st.button("Run Monte Carlo Simulation"):
    with st.spinner("Running simulation..."):
        results = run_monte_carlo(graph, runs=simulation_runs, seed=25)
        summary = summarize_simulation(results)

    st.session_state["simulation_results"] = results
    st.session_state["simulation_summary"] = summary

if "simulation_results" in st.session_state:
    results = st.session_state["simulation_results"]
    summary = st.session_state["simulation_summary"]

    st.markdown("### Simulation Summary")

    sim_col1, sim_col2, sim_col3 = st.columns(3)

    with sim_col1:
        st.metric("AI patrol avg cost", f"{summary['ai_avg_cost']:.3f}")
        st.metric("AI patrol wins", summary["ai_wins"])

    with sim_col2:
        st.metric("Shortest avg cost", f"{summary['shortest_avg_cost']:.3f}")
        st.metric("Shortest wins", summary["shortest_wins"])

    with sim_col3:
        st.metric("Ties", summary["ties"])
        st.metric(
            "Avg sustainability advantage",
            f"{summary['ai_avg_sustainability'] - summary['shortest_avg_sustainability']:.3f}",
        )

    st.markdown("### Strategy Comparison")

    comparison_table = pd.DataFrame(
        {
            "Metric": [
                "Average realized cost",
                "Cost standard deviation",
                "Average sustainability score",
                "Average inspection priority",
                "Wins",
            ],
            "AI Patrol": [
                round(summary["ai_avg_cost"], 3),
                round(summary["ai_std"], 3),
                round(summary["ai_avg_sustainability"], 3),
                round(summary["ai_avg_priority"], 3),
                summary["ai_wins"],
            ],
            "Shortest": [
                round(summary["shortest_avg_cost"], 3),
                round(summary["shortest_std"], 3),
                round(summary["shortest_avg_sustainability"], 3),
                round(summary["shortest_avg_priority"], 3),
                summary["shortest_wins"],
            ],
        }
    )

    st.dataframe(comparison_table, use_container_width=True, hide_index=True)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("#### Average Cost")
        cost_comparison = pd.DataFrame(
            {
                "Strategy": ["AI Patrol", "Shortest"],
                "Average Cost": [
                    summary["ai_avg_cost"],
                    summary["shortest_avg_cost"],
                ],
            }
        ).set_index("Strategy")
        st.bar_chart(cost_comparison)

    with chart_col2:
        st.markdown("#### Win Count")
        win_comparison = pd.DataFrame(
            {
                "Strategy": ["AI Patrol", "Shortest", "Tie"],
                "Count": [
                    summary["ai_wins"],
                    summary["shortest_wins"],
                    summary["ties"],
                ],
            }
        ).set_index("Strategy")
        st.bar_chart(win_comparison)

    st.markdown("### Cost Across Simulation Runs")

    cost_chart = results[["run", "ai_patrol_cost", "shortest_cost"]].set_index("run")
    st.line_chart(cost_chart)

    st.markdown("### Sample Simulation Data")
    st.dataframe(results.head(20), use_container_width=True)

    csv_data = results.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download simulation results as CSV",
        data=csv_data,
        file_name="campus_patrol_simulation_results.csv",
        mime="text/csv",
    )

st.markdown("---")

st.markdown("### AI Techniques Demonstrated")

st.write(
    """
    **Graph search:** Campus buildings are represented as nodes, and walkable paths are represented as edges.

    **Weighted route planning:** The shortest route minimizes distance, while the AI patrol route uses a custom cost function.

    **Constraint satisfaction:** Limited facilities resources are assigned to route stops while respecting eligibility and adjacency constraints.

    **Monte Carlo simulation:** The app evaluates both strategies across randomized patrol conditions.

    **Facilities management simulation:** The AI patrol route considers inspection priority, sustainability score, and operational risk.
    """
)
