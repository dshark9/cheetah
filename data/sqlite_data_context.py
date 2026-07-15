from data.data_context import DataContext
import sqlite3, sys

class SqliteDataContext(DataContext):
    def __init__(self, db_path="navigation.db"):
        self.db_path = db_path
        self.initialize_database()

    def initialize_database(self):
        """Create the database tables if they don't already exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS nodes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS edges (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_id INTEGER NOT NULL,
                    end_id INTEGER NOT NULL,
                    weight REAL NOT NULL,
                    heuristic REAL NOT NULL,
                    FOREIGN KEY (start_id) REFERENCES nodes (id),
                    FOREIGN KEY (end_id) REFERENCES nodes (id)
                )
            """)
            conn.commit()

    # nodes
    def get_nodes(self):
        """Retrieve all nodes."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, latitude, longitude FROM nodes")
            nodes = cursor.fetchall()
        return nodes

    def add_node(self, name, latitude, longitude):
        """Add a new node to the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO nodes (name, latitude, longitude)
                    VALUES (?, ?, ?)
                """, (name, latitude, longitude))
                conn.commit()
            return True, "Node added successfully."
        except sqlite3.IntegrityError:
            return False, "Node already exists."

    def modify_node(self, id, name, latitude, longitude):
        """
        Modify a node into the database and if neccesary
        refresh all heuristics associated with the node id.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Find node IDs
                cursor.execute("SELECT latitude, longitude FROM nodes WHERE id = ?", (id,))
                node = cursor.fetchone()
                
                if not node:
                    return False, "Node does not exist."
                
                cursor.execute("""
                    UPDATE nodes
                    SET name = ?
                      , latitude = ?
                      , longitude = ?
                    WHERE id = ?
                """, (name, latitude, longitude, id))

                if node[0] != latitude or node[1] != longitude:
                    # self.__refresh_heuristics(id, cursor)
                    
                    #"""Refresh all heuristics associated with the node id."""
                    # get all edges to refresh the heuristic
                    cursor.execute("""
                        SELECT edges.id, n1.latitude, n1.longitude, n2.latitude, n2.longitude
                        FROM edges
                        JOIN nodes n1 ON edges.start_id = n1.id
                        JOIN nodes n2 ON edges.end_id = n2.id
                        WHERE edges.start_id = ? OR edges.end_id = ?
                    """, (id, id))
                    edges = cursor.fetchall()

                    if edges:
                        for edge in edges:
                            start_node_coord = [edge[1], edge[2]]
                            end_node_coord = [edge[3], edge[4]]
                            heuristic = self.calculate_heuristic(start_node_coord, end_node_coord)
                            # Refresh the heuristic associated with the last inserted edge
                            cursor.execute("UPDATE edges SET heuristic = ? WHERE id = ?", (heuristic, edge[0]))

                conn.commit()

            return True, "Node updated successfully."
        except sqlite3.IntegrityError:
            return False, "Invalid operation."

    def delete_node(self, id):
        """Delete a node."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM nodes WHERE id = ?", (id,))
            node = cursor.fetchone()
            if not node:
                return False, "Node does not exist."
            
            cursor.execute("DELETE FROM nodes WHERE id = ?", (id,))
            cursor.execute("DELETE FROM edges WHERE start_id = ? OR end_id = ?", (id, id))
            conn.commit()

        return True, "Node deleted successfully."

    # edges
    def get_edges(self):
        """Retrieve all edges."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT edges.id, n1.name start_node, n1.id start_node_id, n2.name end_node, n2.id end_node_id, edges.weight, edges.heuristic
                FROM edges
                JOIN nodes n1 ON edges.start_id = n1.id
                JOIN nodes n2 ON edges.end_id = n2.id
            """)
            edges = cursor.fetchall()
        return edges

    def get_edges_graph(self):
        """Retrieve all edges."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT edges.id, start_node.name, end_node.name, edges.weight, edges.heuristic
                FROM edges
                JOIN nodes start_node ON edges.start_id = start_node.id
                JOIN nodes end_node ON edges.end_id = end_node.id
            """)
            edges = cursor.fetchall()
        return edges

    def add_edge(self, start_id, end_id, weight):
        """Add an edge between two nodes."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Find the edge by nodes id
                cursor.execute("SELECT weight FROM edges WHERE start_id = ? AND end_id = ?", (start_id, end_id))
                existed_edge = cursor.fetchone()

                if existed_edge:
                    return False, "There is already an edge between current two nodes."
                
                # Find node IDs
                cursor.execute("SELECT latitude, longitude FROM nodes WHERE id = ?", (start_id,))
                start = cursor.fetchone()
                cursor.execute("SELECT latitude, longitude FROM nodes WHERE id = ?", (end_id,))
                end = cursor.fetchone()

                if not start or not end:
                    return False, "One or both nodes do not exist."
                
                start_coordinates = [start[0], start[1]]
                end_coordinates = [end[0], end[1]]
                heuristic = self.calculate_heuristic(start_coordinates, end_coordinates)
                
                # Add the edge
                cursor.execute("""
                    INSERT INTO edges (start_id, end_id, weight, heuristic)
                    VALUES (?, ?, ?, ?)
                """, (start_id, end_id, weight, heuristic))

                conn.commit()

            return True, "Edge added successfully."
        except sqlite3.IntegrityError:
            return False, "Edge already exists."

    def modify_edge(self, id, weight=None, blocked=False):
        """
        Modify an edge's weight or block it.
        :param id: Id of the edge.
        :param weight: New weight for the edge (optional).
        :param blocked: Set to True to block the edge (weight = infinity).
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Find edge by id
            cursor.execute("SELECT id FROM edges WHERE id = ?", (id,))
            edge = cursor.fetchone()

            if not edge:
                return False, "Edge does not exist."

            # # Update or block the edge
            # if blocked:
            #     weight = float(sys.maxsize)

            if weight is None:
                return False, "Invalid operation: Weight must have a valid value."
            
            cursor.execute("""
                UPDATE edges
                SET weight = ?
                WHERE id = ?
            """, (weight, id))
            conn.commit()
            return True, f"Edge {'blocked' if blocked else 'modified'} successfully."
    
    def block_unblock_edge(self, id, blocked):
        """
        Modify an edge's block it.
        :param id: Id of the edge.
        :param blocked: Set to True to block the edge (weight *= 1M).
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Find edge by id
            cursor.execute("SELECT weight, heuristic FROM edges WHERE id = ?", (id,))
            edge_heuristic = cursor.fetchone()

            if not edge_heuristic:
                return False, "Edge does not exist."

            factor = 1000000
            # Update or block the edge
            heuristic = edge_heuristic[0]
            if blocked == True:
                if heuristic < (factor/10):
                    heuristic = float(heuristic * factor)
            else:
                if heuristic > (factor/10):
                    heuristic = float(heuristic / factor)

            if heuristic is None:
                return False, "Invalid operation: Weight must have a valid value."
            
            cursor.execute("""
                UPDATE edges
                SET weight = ?
                WHERE id = ?
            """, (heuristic, id))
            conn.commit()
            return True, f"Edge {'blocked' if blocked else 'unblocked'} successfully."

    def modify_edge_by_nodes_id(self, start_id, end_id, new_weight=None, blocked=False, bidirectional=True):
        """
        Modify an edge's weight or block it.
        :param start_id: Id of the start node.
        :param end_id: Id of the end node.
        :param new_weight: New weight for the edge (optional).
        :param blocked: Set to True to block the edge (weight = infinity).
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Find node IDs
            cursor.execute("SELECT id FROM nodes WHERE id = ?", (start_id))
            start = cursor.fetchone()
            cursor.execute("SELECT id FROM nodes WHERE id = ?", (end_id))
            end = cursor.fetchone()

            if not start or not end:
                return False, "One or both nodes do not exist."

            # Update or block the edge
            if blocked:
                new_weight = float("inf")
            if new_weight is not None:
                cursor.execute("""
                    UPDATE edges
                    SET weight = ?
                    WHERE start_id = ? AND end_id = ?
                """, (new_weight, start[0], end[0]))

                if bidirectional:
                    cursor.execute("""
                        UPDATE edges
                        SET weight = ?
                        WHERE start_id = ? AND end_id = ?
                    """, (new_weight, end_id, start_id))
                    conn.commit()
                
                return True, f"Edge {'blocked' if blocked else 'modified'} successfully."

            return False, "Invalid operation."

    def delete_edge(self, id):
        """Delete an edge."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM edges WHERE id = ?", (id,))
            edge = cursor.fetchone()
            if not edge:
                return False, "Edge does not exist."
            
            cursor.execute("DELETE FROM edges WHERE id = ?", (id,))

            conn.commit()
        return True, "Edge deleted successfully."

    
    # # heuristics
    # def refresh_heuristics(self, node_id, cursor):
    #     """Refresh all heuristics associated with the node id."""
    #     # get all edges to refresh the heuristic
    #     cursor.execute("""
    #         SELECT edges.id, n1.latitude, n1.longitude, n2.latitude, n2.longitude
    #         FROM edges
    #         JOIN nodes n1 ON edges.start_id = n1.id
    #         JOIN nodes n2 ON edges.end_id = n2.id
    #         WHERE edges.start_id = ? OR edges.end_id = ?
    #     """, (node_id, node_id))
    #     edges = cursor.fetchall()

    #     if edges:
    #         for edge in edges:
    #             start_node_coord = [edge[1], edge[2]]
    #             end_node_coord = [edge[3], edge[4]]
    #             heuristic = self.calculate_heuristic(start_node_coord, end_node_coord)
    #             # Refresh the heuristic associated with the last inserted edge
    #             cursor.execute("""UPDATE edges SET heuristic = ? WHERE id = ?""", (heuristic, edge.id))
