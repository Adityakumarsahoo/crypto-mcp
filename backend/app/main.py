from fastapi import FastAPI
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from app.api import router
from app.exceptions import exchange_exception_handler, ExchangeError
from app import exchange_client
from app.broadcaster import broadcaster

app = FastAPI(title="Crypto MCP Server", version="0.1.0")
app.include_router(router, prefix="/api")

origins = [
    "http://localhost",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(ExchangeError, exchange_exception_handler)

@app.on_event("startup")
async def startup_event():
    await broadcaster.start()

@app.on_event("shutdown")
async def shutdown_event():
    await broadcaster.stop()
    await exchange_client.close_all_exchanges()

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
