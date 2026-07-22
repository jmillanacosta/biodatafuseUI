import asyncio
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from . import api, models, database
from .config import get_settings
from .services.rdf_service import sweep_old_rdf_generations
import logging
import time

settings = get_settings()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="BioDataFuse API")

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Log incoming request.
    logger.info(f"{request.method} {request.url.path} - Client: {request.client.host}")

    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - "
        f"{response.status_code} ({process_time:.3f}s)"
    )
    return response

@app.exception_handler(404)
async def not_found_handler(request: Request, exc: HTTPException):
    logger.warning(f"404 NOT FOUND: {request.method} {request.url.path}")
    return JSONResponse(
        status_code=404,
        content={"detail": "Endpoint not found"},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Every route is exposed once, under /api. api_router carries the prefix.
app.include_router(api.api_router)

@app.on_event("startup")
async def startup_event():
    logger.info("BioDataFuse API starting up")
    async with database.engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    logger.info("Database tables created")

    loop = asyncio.get_running_loop()
    await loop.run_in_executor(None, sweep_old_rdf_generations)

