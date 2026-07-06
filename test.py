from fastapi import FastAPI, Request, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI()


tickets_db = [
    {
        "id": 1,
        "movie_name": "Doctor Strange 3",
        "room_code": "IMAX-01",
        "quantity": 2,
        "status": "confirmed",
        "created_at": "2026-07-01T19:00:00Z"
    },
    {
        "id": 2,
        "movie_name": "Avatar 3",
        "room_code": "PREMIUM-02",
        "quantity": 1,
        "status": "confirmed",
        "created_at": "2026-07-01T20:15:00Z"
    }
]


# Model request tạo vé
class TicketCreate(BaseModel):
    movie_name: str = Field(..., min_length=1)
    room_code: str = Field(..., min_length=1)
    quantity: int = Field(..., ge=1, le=10)


# Model response chung
class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    errors: Optional[Any]
    timestamp: str
    path: str


def create_response(request, status_code: int, message: str, data=None, error=None):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        errors=error,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )


# HTTP Exception Handler
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    response = create_response(
        request,
        exc.status_code,
        "Failed",
        error=exc.detail
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )


# Validation Exception Handler
@app.exception_handler(RequestValidationError)
def validation_handler(request: Request, exc: RequestValidationError):
    response = create_response(
        request,
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        "Validation failed",
        error=exc.errors()
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=response.model_dump()
    )


# Global Exception Handler
@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    response = create_response(
        request,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        "Failed",
        error=str(exc)
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )


# Lấy danh sách vé
@app.get("/tickets")
def get_tickets(req: Request):
    return create_response(
        req,
        status.HTTP_200_OK,
        "Success",
        data=tickets_db
    )


# Tạo mới vé
@app.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket(req: Request, ticket: TicketCreate):

    # Kiểm tra trùng movie_name và room_code
    for item in tickets_db:
        if (
            item["movie_name"] == ticket.movie_name
            and item["room_code"] == ticket.room_code
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ticket for this movie in this room already exists."
            )

    # Tạo vé mới
    new_ticket = {
        "id": len(tickets_db) + 1,
        "movie_name": ticket.movie_name,
        "room_code": ticket.room_code,
        "quantity": ticket.quantity,
        "status": "confirmed",
        "created_at": datetime.now().isoformat()
    }

    tickets_db.append(new_ticket)

    return create_response(
        req,
        status.HTTP_201_CREATED,
        "Ticket created successfully",
        data=new_ticket
    )
