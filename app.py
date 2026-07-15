from flask import Flask, render_template, request, redirect, url_for, jsonify, request
from data.sqlite_data_context import SqliteDataContext
from algorithms.bidirectional_a_star import bidirectional_a_star
import time

app = Flask(__name__)
db_context = SqliteDataContext()

@app.route("/")
def index():
    """Home page with options for actions."""
    return render_template("index.html")

@app.route("/add_node", methods=["GET", "POST"])
def add_node():
    """Add a new node."""
    if request.method == "POST":
        name = request.form["name"]
        latitude = float(request.form["latitude"])
        longitude = float(request.form["longitude"])

        success, message = db_context.add_node(name, latitude, longitude)
        if not success:
            return render_template("add_node.html", message=message, nodes=db_context.get_nodes())

        return redirect(url_for("index"))

    return render_template("add_node.html", nodes=db_context.get_nodes())

@app.route('/view_nodes')
def view_nodes():
    nodes = db_context.get_nodes()
    return render_template('view_nodes.html', nodes=nodes)

@app.route("/modify_node", methods=["GET", "POST"])
def modify_node():
    """Modify an existing node."""
    nodes = db_context.get_nodes()
    if request.method == "POST":
        id = request.form["id"]
        name = request.form["name"]
        latitude = float(request.form["latitude"])
        longitude = float(request.form["longitude"])

        success, message = db_context.modify_node(id, name, latitude, longitude)
        #if not success:
        return render_template("modify_node.html", message=message, nodes=nodes)

        #return redirect(url_for("index"))

    return render_template("modify_node.html", nodes=nodes)

@app.route("/add_edge", methods=["GET", "POST"])
def add_edge():
    """Add a new edge."""
    nodes = db_context.get_nodes()
    if request.method == "POST":
        start_id = request.form["start_id"]
        end_id = request.form["end_id"]
        weight = float(request.form["weight"])

        success, message = db_context.add_edge(start_id, end_id, weight)
        if not success:
            return render_template("add_edge.html", message=message, nodes=nodes)

        return redirect(url_for("index"))

    return render_template("add_edge.html", nodes=nodes)

@app.route("/modify_edge", methods=["GET", "POST"])
def modify_edge():
    """Modify an existing edge."""
    nodes = db_context.get_nodes()
    if request.method == "POST":
        start_id = request.form["start_id"]
        end_id = request.form["end_id"]
        blocked = "blocked" in request.form
        new_weight = float(request.form["weight"]) if not blocked else None

        success, message = db_context.modify_edge(start_id, end_id, new_weight, blocked)
        #if not success:
        return render_template("modify_edge.html", message=message, nodes=nodes)

        #return redirect(url_for("index"))

    return render_template("modify_edge.html", nodes=nodes)

@app.route("/shortest_path", methods=["GET", "POST"])
def shortest_path():
    """Find the shortest path."""
    nodes = db_context.get_nodes()
    if request.method == "POST":
        start = request.form["start"]
        goal = request.form["goal"]

        graph = db_context.build_graph()
        path = bidirectional_a_star(graph, start, goal)

        if path:
            path_coords = [graph[node]["coordinates"] for node in path]
            message = f"Shortest path: {' -> '.join(path)}"
        else:
            path_coords = []
            message = "No path found."

        return render_template("shortest_path.html", message=message, nodes=nodes, path_coords=path_coords)

    return render_template("shortest_path.html", nodes=nodes, path_coords=[])

# controller
@app.route("/nodes", methods=["GET"])
def manage_nodes():
    # Get all nodes for display
    nodes = db_context.get_nodes()
    return render_template("nodes.html", nodes=nodes)

@app.route("/edges", methods=["GET"])
def manage_edges():
    # Get all nodes for display
    edges = db_context.get_edges()
    return render_template("edges.html", edges=edges)

# api
# shortest_path"
@app.route("/api/shortest_path", methods=["POST"])
def api_shortest_path():
    """Calculate the shortest path between two nodes."""
    data = request.json
    start_node = data["start_node"]
    goal_node = data["goal_node"]

    # Build the graph from the database
    graph = db_context.build_graph()
    start_time = time.time()
    path = bidirectional_a_star(graph, start_node, goal_node)
    end_time = time.time()
    execution_time = (end_time - start_time) * 1000

    if path:
        path_coords = [graph[node]["coordinates"] for node in path]
        message = f"Shortest path: {' -> '.join(path)}"
    else:
        path_coords = []
        message = "No path found."

    return jsonify({"path_coords": path_coords, "message": message, "algorithm_execution_time": execution_time})

# nodes
@app.route("/api/nodes", methods=["GET"])
def api_get_nodes():
    nodes = db_context.get_nodes()
    return jsonify([{"id": node[0], "name": node[1], "latitude": node[2], "longitude": node[3]} for node in nodes])

@app.route("/api/nodes", methods=["POST"])
def api_add_node():
    data = request.json
    name = data["name"]
    latitude = data["latitude"]
    longitude = data["longitude"]
    success, message = db_context.add_node(name, latitude, longitude)
    return jsonify({"success": success, "message": message})

@app.route("/api/nodes/<int:id>", methods=["PUT"])
def api_update_node(id):
    data = request.json
    name = data["name"]
    latitude = data["latitude"]
    longitude = data["longitude"]

    success, message = db_context.modify_node(id, name, latitude, longitude)
    return jsonify({"success": success, "message": message})

@app.route("/api/nodes/<string:id>", methods=["DELETE"])
def api_delete_node(id):
    success, message = db_context.delete_node(id)
    return jsonify({"success": success, "message": message})

#edges
@app.route("/api/edges", methods=["GET"])
def api_get_edges():
    edges = db_context.get_edges()
    return jsonify([{
        "id": edge[0],
        "start_node": edge[1],
        "start_node_id": edge[2],
        "end_node": edge[3],
        "end_node_id": edge[4],
        "weight": edge[5],
        "heuristic": edge[6]
        } for edge in edges])

@app.route("/api/graph", methods=["GET"])
def api_get_graph():
    graph = db_context.build_graph()
    return jsonify(graph)

@app.route("/api/edges", methods=["POST"])
def api_add_edge():
    data = request.json
    start_node_id = data["start_node_id"]
    end_node_id = data["end_node_id"]
    weight = data["weight"]
    success, message = db_context.add_edge(start_node_id, end_node_id, weight)
    return jsonify({"success": success, "message": message})

@app.route("/api/edges/<int:id>", methods=["PUT"])
def api_update_edge(id):
    data = request.json
    weight = data["weight"]
    # blocked = data["blocked"]
    # success, message = db_context.modify_edge(id, weight, blocked)
    success, message = db_context.modify_edge(id, weight)
    return jsonify({"success": success, "message": message})

@app.route("/api/edges/<int:id>/blocked", methods=["PATCH"])
def api_block_edge(id):
    data = request.json
    blocked = data["blocked"]
    success, message = db_context.block_unblock_edge(id, blocked)
    return jsonify({"success": success, "message": message})

@app.route("/api/edges/<string:id>", methods=["DELETE"])
def api_delete_edge(id):
    success, message = db_context.delete_edge(id)
    return jsonify({"success": success, "message": message})

if __name__ == "__main__":
    app.run(debug=True)
