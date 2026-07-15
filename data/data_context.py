from abc import ABC, abstractmethod
import math

class DataContext(ABC):

    # nodes
    @abstractmethod
    def get_nodes(self):
        pass

    @abstractmethod
    def add_node(self, name, latitude, longitude):
        pass

    @abstractmethod
    def modify_node(self, id, name, latitude, longitude):
        pass

    @abstractmethod
    def delete_node(self, id):
        pass

    # edges
    @abstractmethod
    def get_edges(self):
        pass

    @abstractmethod
    def get_edges_graph(self):
        pass
    
    @abstractmethod
    def add_edge(self, start_id, end_id, weight, bidirectional=True):
        pass
        
    @abstractmethod
    def modify_edge(self, id, weight=None, blocked=False, bidirectional=True):
        pass

    @abstractmethod
    def block_unblock_edge(self, id, blocked):
        pass

    @abstractmethod
    def modify_edge_by_nodes_id(self, start_id, end_id, new_weight=None, blocked=False, bidirectional=True):
        pass

    @abstractmethod
    def delete_edge(self, id):
        pass

    # heuristics
    # @abstractmethod
    # def refresh_heuristics(self, node_id, cursor):
    #     pass

    # foreign methods
    def calculate_heuristic(self, node1, node2):
        """Calculate the heuristic (Euclidean distance)."""
        return math.sqrt((node1[0] - node2[0]) ** 2 + (node1[1] - node2[1]) ** 2) * 1000

    def build_graph(self):
        """Build the graph as a dictionary for pathfinding."""
        graph = {}
        nodes = self.get_nodes()
        edges = self.get_edges_graph()

        for node in nodes:
            node_name = node[1]
            x, y = node[2], node[3]
            graph[node_name] = {"coordinates": [x, y], "edges": {}}

        for edge in edges:
            _, start_name, end_name, weight, heuristic = edge
            edge_details = {"weight": weight, "heuristic": heuristic}
            graph[start_name]["edges"][end_name] = edge_details
            graph[end_name]["edges"][start_name] = edge_details
            #         graph[start_id]["edges"][end_id] = weight
            #         graph[end_id]["edges"][start_id] = weight

        return graph
