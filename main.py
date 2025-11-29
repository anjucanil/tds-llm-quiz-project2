# main.py
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from solver import solve_quiz
import asyncio

app = FastAPI()

SECRET = "mysharedsecret123"  # replace with your real secret


@app.post("/")
async def endpoint(req: Request):
    try:
        body = await req.json()
    except:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    # Validate secret
    if body.get("secret") != SECRET:
        return JSONResponse({"error": "Forbidden"}, status_code=403)

    email = body.get("email")
    url = body.get("url")

    if not email or not url:
        return JSONResponse({"error": "Missing fields"}, status_code=400)

    # Solve
    asyncio.create_task(solve_quiz(email, body["secret"], url))

    return {"status": "accepted", "message": "Solving quiz..."}


@app.get("/")
async def home():
    return {"status": "running"}
