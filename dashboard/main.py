from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pathlib import Path

app = FastAPI(title="CRI Central Swagger")

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Serve index.html using Jinja2 template engine
@app.get("/", tags=["Dashboard"])
def read_dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Optional: serve static files (if any CSS/JS later)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")