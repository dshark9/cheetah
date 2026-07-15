import heapq
import math
import sys

def calculate_heuristic(node1, node2):
    """Calculate the heuristic (Euclidean distance)."""
    return math.sqrt((node1[0] - node2[0]) ** 2 + (node1[1] - node2[1]) ** 2)

def get_heuristic(graph, start_node, goal_node):
    if start_node == goal_node:
        return 0
    
    if  goal_node in graph[start_node]["edges"]: 
        return graph[start_node]["edges"][goal_node]["heuristic"]
    
    return calculate_heuristic(graph[start_node]["coordinates"], graph[goal_node]["coordinates"])

def reconstruct_path(forward_path, backward_path, meet_node):
    """
    Reconstruct the shortest path using the intersection point from the forward
    and backward searches.
    """
    path = []
    # Backtrace from the meeting node in the forward path
    current = meet_node
    while current:
        path.append(current)
        current = forward_path.get(current)
    path.reverse()

    # Add the backward path excluding the meeting node
    current = backward_path.get(meet_node)
    while current:
        path.append(current)
        current = backward_path.get(current)

    return path

def bidirectional_a_star(graph, start, goal):
    """
    Bidirectional A* search algorithm.
    
    :param graph: Dictionary where keys are node names and values contain:
                  - "coordinates": Tuple (x, y)
                  - "edges": Dictionary of neighbors and their weights
    :param start: Start node name
    :param goal: Goal node name
    :return: List of nodes in the shortest path, or None if no path is found.
    """
    if start not in graph or goal not in graph:
        return None

    # Initialize forward and backward search
    forward_open = [(0 + get_heuristic(graph, start, goal), start)]
    backward_open = [(0 + get_heuristic(graph, goal, start), goal)]
    # forward_open = [(0 + heuristic(graph[start]["coordinates"], graph[goal]["coordinates"]), start)]
    # backward_open = [(0 + heuristic(graph[goal]["coordinates"], graph[start]["coordinates"]), goal)]
    
    forward_g = {start: 0}
    backward_g = {goal: 0}
    
    forward_path = {start: None}
    backward_path = {goal: None}
    
    forward_closed = set()
    backward_closed = set()

    while forward_open and backward_open:
        # Expand the forward frontier
        forward_cost, forward_node = heapq.heappop(forward_open)
        if forward_node in backward_closed:
            return reconstruct_path(forward_path, backward_path, forward_node)
        forward_closed.add(forward_node)

        for neighbor, edge in graph[forward_node]["edges"].items():
            if neighbor in forward_closed:
                continue
            tentative_g = forward_g[forward_node] + edge["weight"]
            if tentative_g < forward_g.get(neighbor, float(sys.maxsize)):
                forward_g[neighbor] = tentative_g
                forward_path[neighbor] = forward_node
                heur=get_heuristic(graph, neighbor, goal)
                f_score = tentative_g + heur
                # f_score = tentative_g + heuristic(graph[neighbor]["coordinates"], graph[goal]["coordinates"])
                heapq.heappush(forward_open, (f_score, neighbor))

        # Expand the backward frontier
        backward_cost, backward_node = heapq.heappop(backward_open)
        if backward_node in forward_closed:
            return reconstruct_path(forward_path, backward_path, backward_node)
        backward_closed.add(backward_node)

        for neighbor, edge in graph[backward_node]["edges"].items():
            if neighbor in backward_closed:
                continue
            tentative_g = backward_g[backward_node] + edge["weight"]
            if tentative_g < backward_g.get(neighbor, float(sys.maxsize)):
                backward_g[neighbor] = tentative_g
                backward_path[neighbor] = backward_node
                f_score = tentative_g + get_heuristic(graph, neighbor, start)
                # f_score = tentative_g + heuristic(graph[neighbor]["coordinates"], graph[start]["coordinates"])
                heapq.heappush(backward_open, (f_score, neighbor))

    # If no path is found
    return None
