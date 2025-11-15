from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from fastapi import Request

class ExchangeError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)

async def exchange_exception_handler(request: Request, exc: ExchangeError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "exchange_error", "message": exc.detail},
    )
