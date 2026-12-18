import os
import contextlib
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from app.auth.router import router as auth_router, projects_router
from app.agent.router import router as agent_router
from app.workflow.router import router as workflow_router
from app.execution.router import router as execution_router
from app.memory.router import router as memory_router
from app.observability.router import router as observability_router
from app.analytics.router import router as analytics_router
from app.workspace.router import router as workspace_router
from app.agent.swarm_router import router as swarm_router
from app.api.multimodal_router import router as multimodal_router

from app.common.socket import sio
import socketio

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    from app.workflow.scheduler import init_scheduler
    import asyncio
    asyncio.create_task(init_scheduler())
    yield
    # We could shutdown scheduler here if needed

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise-grade Multi-Agent AI Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Setup Socket.IO
sio_app = socketio.ASGIApp(socketio_server=sio, socketio_path='/')
app.mount('/socket.io', sio_app)

# Set all CORS enabled origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.enterprise.metrics import setup_metrics
from app.auth.sso import require_sso_token
from fastapi import Depends

setup_metrics(app)

from app.agent.playground_router import router as playground_router

# API Gateway Router setup with SSO Enforcement
api_v1_router = FastAPI() # Could be APIRouter but we just use dependencies
# For simplicity, we just add Depends directly to the main app include_routers
# Alternatively, wrap them in a prefix
app.include_router(auth_router, prefix="/api/v1", tags=["Authentication"])
app.include_router(projects_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(agent_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(workflow_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(execution_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(memory_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(playground_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(observability_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(analytics_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(workspace_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(swarm_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])
app.include_router(multimodal_router, prefix="/api/v1", dependencies=[Depends(require_sso_token)])

import os
from fastapi.staticfiles import StaticFiles

# Create outputs dir if it doesn't exist
outputs_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "outputs"))
os.makedirs(outputs_dir, exist_ok=True)

app.mount("/outputs", StaticFiles(directory=outputs_dir), name="outputs")

@app.get("/")
def root():
    return {"message": f"Welcome to the {settings.PROJECT_NAME} API"}
