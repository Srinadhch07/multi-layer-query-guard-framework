from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.requests import Request
from fastapi.exceptions import HTTPException
import logging
import time
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Create console handler
handler = logging.StreamHandler()
handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

# Attach formatter to handler
handler.setFormatter(formatter)

# Add handler to logger
logger.addHandler(handler)

from app.routers.user.user_routes.v4 import chats
from app.ml_models.model.run_model import chat_context_lock

app = FastAPI(title="Query control framework in stateless LLM Deployment.",version = "1.0.1", docs_url="/docs", debug=True)

app.include_router(chats.router, prefix="/api", tags=["conversation"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],    
    allow_headers=["*", "Authorization"],
)


@app.middleware("http")
async def add_response_time(request: Request, call_next):
    start_time = time.time()

    response = await call_next(request)

    process_time = (time.time() - start_time) * 1000  # ms
    response.headers["X-Process-Time"] = str(round(process_time, 2)) + "ms"

    return response

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    logger.error(f"HTTPException Raised: status={exc.status_code}, detail={exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

@app.on_event("startup")
async def initilise_chat_model():
    logger.debug(f"Loading model...")
    chat_context_lock()
    logger.debug(f"Model loaded successfully.")

@app.get("/") 
def home():
    return {"message": "API's are running..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
