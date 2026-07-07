"""Travel Agent backend — FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config import settings
from app.graph.driver import get_graph_driver, close_graph_driver


limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown hooks."""
    # Startup: initialize graph connection
    driver = get_graph_driver()
    driver.verify_connectivity()
    app.state.graph_driver = driver
    yield
    # Shutdown: close graph connection
    close_graph_driver()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)
app.state.limiter = limiter

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers (imported lazily to avoid circular imports) ──

from app.api.chat import router as chat_router
from app.api.planning import router as planning_router
from app.api.user import router as user_router

app.include_router(chat_router, prefix="/api/chat", tags=["chat"])
app.include_router(planning_router, prefix="/api/planning", tags=["planning"])
app.include_router(user_router, prefix="/api/user", tags=["user"])


@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "0.1.0"}
