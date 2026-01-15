from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import httpx
import jwt
from typing import Optional

SECRET_KEY = "your_secret_key_here"
ALGORITHM = "HS256"

def verify_jwt(credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

app = FastAPI(title="CRI Gateway API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", tags=["Gateway"])
def read_root():
    return {"message": "Welcome to the CRI Gateway"}

@app.get("/void/visualizations", tags=["V.O.I.D."])
async def get_visualizations(credentials: HTTPAuthorizationCredentials = Depends(verify_jwt)):
    async with httpx.AsyncClient() as client:
        response = await client.get("http://void-service:8001/void/visualizations")
        response.raise_for_status()
        return response.json()

@app.get("/mind/insights", tags=["M.I.N.D."])
async def get_insights(credentials: HTTPAuthorizationCredentials = Depends(verify_jwt)):
    async with httpx.AsyncClient() as client:
        response = await client.get("http://mind-service:8002/insights")
        response.raise_for_status()
        return response.json()

@app.post("/mind/collect", tags=["M.I.N.D."])
async def collect_data(data: dict, credentials: HTTPAuthorizationCredentials = Depends(verify_jwt)):
    async with httpx.AsyncClient() as client:
        response = await client.post("http://mind-service:8002/collect", json=data)
        response.raise_for_status()
        return response.json()

@app.get("/token", tags=["JWT"])
def generate_token(username: Optional[str] = "test_user"):
    payload = {"username": username}
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"token": token}

@app.post("/void/session/start", tags=["V.O.I.D."])
async def start_void_session(data: dict):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post("http://void-service:8001/void/start", json=data)
            response.raise_for_status()
            return response.json()
        except httpx.RequestError as exc:
            raise HTTPException(status_code=500, detail=f"Error connecting to V.O.I.D. service: {exc}")
