from fastapi import FastAPI

app = FastAPI(title="M.I.N.D. Service")

@app.post("/collect", tags=["M.I.N.D."])
def collect_data(data: dict):
    # Return aggregated insights (placeholder logic)
    return {"message": "Data collected successfully"}

@app.get("/insights", tags=["M.I.N.D."])
def get_insights():
    # Return aggregated insights (placeholder logic)
    return {"insights": "Example aggregated insights"}