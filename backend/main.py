from fastapi import FastAPI, HTTPException
from database import neo4j_db

app = FastAPI(title="CRI Backend API")

@app.post("/users/", tags=["Users"])
def create_user(username: str):
    neo4j_db.query("CREATE (:User {username: $username})", {"username": username})
    return {"message": f"User '{username}' created."}

@app.post("/sessions/", tags=["Sessions"])
def create_session(session_id: str, username: str):
    query = """
    MATCH (u:User {username: $username})
    CREATE (s:Session {id: $session_id, startTime: datetime()})
    CREATE (u)-[:STARTS]->(s)
    RETURN s
    """
    records = neo4j_db.query(query, {"username": username, "session_id": session_id})
    if not records:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": f"Session '{session_id}' started."}

@app.get("/users/{username}/sessions", tags=["Sessions"])
def get_user_sessions(username: str):
    query = "MATCH (u:User {username: $username})-[:STARTS]->(s:Session) RETURN s"
    result = neo4j_db.query(query, {"username": username})
    sessions = [{"id": record["s"].get("id"), "startTime": record["s"].get("startTime")} for record in result]
    return sessions

@app.get("/", tags=["Health"])
def root():
    return {"message": "CRI Backend is up!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
