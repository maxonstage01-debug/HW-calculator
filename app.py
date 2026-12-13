"""Small arithmetic API."""

import math
import os
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, StrictFloat, StrictInt


VERSION = os.getenv("APP_VERSION", "dev")
app = FastAPI(title="HW Calculator", version=VERSION)


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    # Avoid echoing raw input (including non-finite JSON numbers) in errors.
    return JSONResponse(status_code=422, content={"detail": "Invalid calculation request"})


class Calculation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    operation: Literal["add", "subtract", "multiply", "divide", "modulo"]
    a: StrictInt | StrictFloat
    b: StrictInt | StrictFloat


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "version": os.getenv("APP_VERSION", "dev")}


@app.post("/calculate")
def calculate(payload: Calculation) -> dict[str, float]:
    try:
        a = float(payload.a)
        b = float(payload.b)
    except OverflowError as exc:
        raise HTTPException(status_code=422, detail="Numbers are out of range") from exc

    if not math.isfinite(a) or not math.isfinite(b):
        raise HTTPException(status_code=422, detail="Numbers must be finite")

    if payload.operation == "add":
        result = a + b
    elif payload.operation == "subtract":
        result = a - b
    elif payload.operation == "multiply":
        result = a * b
    else:
        if b == 0:
            raise HTTPException(status_code=422, detail="Division by zero")
        result = a / b if payload.operation == "divide" else a % b

    if not math.isfinite(result):
        raise HTTPException(status_code=422, detail="Result is out of range")
    return {"result": result}
