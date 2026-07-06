from fastapi import FastAPI, status, Request, HTTPException
from typing import Any
from enum import Enum
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "delayed", "created_at": "2026-07-01T07:30:00Z"}
]

app = FastAPI()

def ResponApi(
    statusCode : int,
    message : str,
    data : Any,
    error : None,
    path : str = ""
):
    return {
    "statusCode": statusCode,
    "message": message,
    "data": data,
    "error": error,
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "path": path
    }
    
@app.exception_handler(HTTPException)
async def http_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=ResponApi(
            statusCode=exc.status_code,
            message=exc.detail,
            data=None,
            error=exc.detail,
            path=request.url.path
        )
    )
    
class StatusFights(str, Enum):
    scheduled = "scheduled"
    delayed = "delayed"
    landed = "landed"
    
class Flight(BaseModel):
    flight_number: str = Field(min_length=5, max_length=10)
    destination: str 
    available_seats: int = Field(ge=1)
    status: StatusFights = StatusFights.scheduled
    created_at: datetime = datetime.now(timezone.utc).isoformat()


@app.get("/flights", status_code=status.HTTP_200_OK)
def get_flights(request : Request, status_flights : str = None):
    if status_flights is None:
        return ResponApi(
            statusCode=status.HTTP_200_OK,
            message="Danh sách chuyến bay",
            data=flights_db,
            error=None,
            path=request.url.path
        )
    flight_status = []
    for flight in flights_db:
        if status_flights == flight["status"]:
            flight_status.append(flight)
            
    return ResponApi(
            statusCode=status.HTTP_200_OK,
            message=f"Danh sách chuyến bay theo trạng thái {status_flights}",
            data=flight_status,
            error=None,
            path=request.url.path
        )
    
@app.post("/flights", status_code=status.HTTP_200_OK)
def add_new_flight(flight: Flight, request: Request):
    for item in flights_db:
        if item["flight_number"] == flight.flight_number:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Lỗi: trùng số bay"
            )
    new_flight = {
        "id": len(flights_db) + 1,
        **flight.model_dump()
    }
    flights_db.append(new_flight)
    return ResponApi(
        statusCode=status.HTTP_201_CREATED,
            message="Tạo Thành Công Chuyến Bay",
            data=new_flight,
            error=None,
            path=request.url.path
    )
