from fastapi import FastAPI, HTTPException
from .models import Package, PackingResponse
from .packing import calculate_packing

app = FastAPI()

@app.post("/api/packing/calculate", response_model=PackingResponse)
def calculate_boxes(packages: list[Package]):
    try:
        result = calculate_packing(packages)
        return result
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get("/", response_model=PackingResponse)
def start_page():
    print("Welcome to package company")

