from neo4j import GraphDatabase


class Neo4jConnection:
    def __init__(self, uri="bolt://neo4j:7687", auth=("neo4j", "testpassword")):
        self.driver = GraphDatabase.driver(uri, auth=auth)

    def query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters)
            return list(result)

    def close(self):
        self.driver.close()


neo4j_db = Neo4jConnection()
