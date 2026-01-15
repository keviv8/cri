import random

from fastapi import FastAPI, APIRouter
from src.rng_module import generate_rng_data
from src.data_storage import save_to_csv
from src.visualization import plot_binary_distribution
from src.shared_state import rng_sessions
from typing import Optional
from pydantic import BaseModel
import threading, time

app = FastAPI(title="V.O.I.D. Service")
void_api = APIRouter(prefix="/void", tags=["V.O.I.D."])

class SessionStartRequest(BaseModel):
    session_id: str
    duration: Optional[int] = 60

def generate_rng_live(session_id, duration):
    print(f"[THREAD START] Started RNG for {session_id}, duration={duration}")
    output = []
    for _ in range(duration):
        bit = random.choice(["0", "1"])
        output.append(bit)
        rng_sessions[session_id] = "".join(output)
        print(f"[THREAD] Writing to shared_state: {session_id} -> {''.join(output)}")
        print(f"[{session_id}] +{bit} -> {rng_sessions[session_id]}")  # Confirm here
        time.sleep(1)

@void_api.post("/start")
def start_session(req: SessionStartRequest):
    if req.session_id in rng_sessions:
        return {"message": f"Session {req.session_id} is already running."}

    thread = threading.Thread(target=generate_rng_live, args=(req.session_id, req.duration or 60))
    thread.start()
    return {"message": f"Session {req.session_id} started."}

@void_api.get("/session/{session_id}/data")
def get_live_rng_data(session_id: str):
    return {"sequence": rng_sessions.get(session_id, "")}

@void_api.get("/session/stream")
def stream_session(session_id: str):
    bits = rng_sessions.get(session_id, "")
    print(f"[STREAM] session_id: {session_id} | bits: {bits}")
    print(f"[STREAM] session_id={session_id} | stored={rng_sessions.get(session_id)}")
    print(f"[STREAM] From shared_state: {rng_sessions.get(session_id)}")
    return {"bits": bits}

@void_api.post("/session/stop")
def stop_session(session_id: str):
    rng_data = generate_rng_data(60)
    save_to_csv(rng_data, f"data/{session_id}.csv")
    return {"message": f"Session {session_id} stopped and data saved."}

@void_api.get("/visualizations")
def get_visualizations():
    data = generate_rng_data()
    save_to_csv(data)
    plot_binary_distribution(data)
    return {"message": "Visualization generated"}

app.include_router(void_api)

@app.get("/", tags=["V.O.I.D."])
def read_root():
    return {"message": "V.O.I.D. Service is Running!"}