# Cheetah App

A lightweight Flask-based navigation and shortest-path application that stores graph data in SQLite and visualizes routes on an interactive Leaflet map.

## Overview

Cheetah App is a small web application for managing nodes and edges in a geographical network and computing the shortest path between two nodes using a bidirectional A* search strategy. It is designed as a simple, self-contained project that can be run locally with Python and Flask.

The application provides:

- A browser-based UI for creating and managing nodes
- Edge management for weighted navigation connections
- Shortest-path computation over the stored graph
- JSON APIs for integration and automation
- SQLite persistence for graph data

## Features

- Add, view, update, and delete nodes
- Add, view, update, and delete edges
- Compute shortest paths using bidirectional A* search
- Visualize routes on an interactive OpenStreetMap-backed map
- Expose REST-style JSON endpoints for nodes, edges, and graph data
- Store all application data in a local SQLite database

## Tech Stack

- Python 3
- Flask
- SQLite
- HTML / CSS / JavaScript
- Leaflet.js for map rendering

## Project Structure

```text
.
├── app.py                     # Flask application entrypoint
├── algorithms/
│   └── bidirectional_a_star.py
├── data/
│   ├── data_context.py
│   └── sqlite_data_context.py
├── static/
│   └── style.css
├── templates/
│   ├── base.html
│   ├── edges.html
│   ├── index.html
│   ├── nodes.html
│   └── shortest_path.html
├── navigation.db              # Local SQLite database
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/dshark9/cheetah-app.git
cd cheetah-app
```

2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the App

From the project root, start the Flask application with:

```bash
python app.py
```

Then open the application in your browser at:

```text
http://127.0.0.1:5000/
```

## API Endpoints

### Nodes

- `GET /api/nodes` — list nodes
- `POST /api/nodes` — create a node
- `PUT /api/nodes/<id>` — update a node
- `DELETE /api/nodes/<string:id>` — delete a node

### Edges

- `GET /api/edges` — list edges
- `POST /api/edges` — create an edge
- `PUT /api/edges/<id>` — update an edge
- `PATCH /api/edges/<id>/blocked` — block or unblock an edge
- `DELETE /api/edges/<string:id>` — delete an edge

### Pathfinding

- `POST /api/shortest_path` — compute the shortest path between two node names
- `GET /api/graph` — return the graph structure

## Database

The app uses SQLite via the file `navigation.db`. The database is initialized automatically when the Flask app starts and the required tables are created if they do not already exist.

## Application Behavior

The main flow is:

1. Create nodes with latitude and longitude values
2. Define weighted edges between nodes
3. Compute the shortest path using the bidirectional A* implementation
4. View the path rendered on the map

## Development Notes

This project is intentionally lightweight and well suited for personal experiments, classroom demonstrations, or prototype navigation systems. If you want to extend it further, the natural next steps are:

- adding authentication
- adding graph import/export
- improving edge validation and UI feedback
- introducing a more advanced routing algorithm or heuristic

## Contributing

Contributions are welcome. If you would like to improve the app:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a pull request

## License

This project is provided for educational and development use.

## Author

Created and maintained by dshark9.
