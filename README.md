# Campus Patrol AI

**Facilities Management Route Simulator**

Campus Patrol AI is an interactive Streamlit dashboard that simulates facilities management patrol routing across a campus environment. The app compares a shortest-distance route with an AI patrol route that considers walking distance, sustainability score, inspection priority, and operational risk.

This project was redesigned as an individual portfolio version inspired by a CISC 440 Artificial Intelligence team final project. The original class project explored campus sustainability using graph search, constraint satisfaction, minimax, and Monte Carlo simulation. This version rebuilds the idea with a cleaner architecture, improved visualization, and recruiter-friendly documentation.

## Demo Preview

### Route Planning Dashboard

![Campus Patrol AI dashboard](results/screenshots/dashboard.png)

### Monte Carlo Simulation

![Monte Carlo simulation results](results/screenshots/monte-carlo.png)

## Project Motivation

Facilities management teams often need to inspect buildings, monitor sustainability resources, and respond to operational issues across a campus. The shortest route is not always the best route because some buildings may have higher inspection priority, higher risk, or stronger sustainability value.

This project models that tradeoff using classical AI techniques.

## Features

- Interactive Streamlit dashboard
- Campus graph visualization using NetworkX and Matplotlib
- Shortest-distance route planning
- AI patrol route planning with a custom weighted cost function
- CSP-style resource allocation for recycling, compost, and maintenance checks
- Minimax risk planning with alpha-beta pruning
- Monte Carlo simulation for route performance under uncertainty
- Downloadable simulation results as CSV

## AI Techniques Used

### Graph Search

Campus buildings are represented as nodes, and walkable paths are represented as weighted edges. The app compares two routing strategies:

- **Shortest Route:** minimizes walking distance.
- **AI Patrol Route:** balances distance, sustainability score, inspection priority, and operational risk.

### Weighted Cost Function

The AI patrol route uses a custom cost function instead of only minimizing distance. This allows the route to prioritize high-value inspection stops and avoid higher-risk tradeoffs.

### Constraint Satisfaction

The resource allocation section recommends where to assign limited facilities resources along the AI patrol route. The constraints include:

- Each building can receive at most one assignment.
- Recycling, compost, and maintenance resources are limited.
- Compost checks are only allowed at eligible buildings.
- Adjacent route stops avoid receiving the same non-empty assignment.

### Minimax with Alpha-Beta Pruning

The minimax section models an adversarial planning problem:

- The facilities team acts as the maximizing player.
- Operational disruptions act as the minimizing player.

The system recommends which building should be protected or inspected first under possible disruptions.

### Monte Carlo Simulation

The Monte Carlo simulation tests route performance under randomized uncertainty, including:

- Walking delays
- Building access issues
- Operational risk penalties
- Sustainability-related costs

The app compares AI patrol routes and shortest routes across hundreds of randomized runs.

## Technologies

- Python
- Streamlit
- NetworkX
- Pandas
- Matplotlib

## Project Structure

```text
campus-patrol-ai/
├── README.md
├── requirements.txt
├── .gitignore
├── app.py
├── src/
│   ├── graph_data.py
│   ├── pathfinding.py
│   ├── monte_carlo.py
│   ├── resource_allocation.py
│   ├── minimax