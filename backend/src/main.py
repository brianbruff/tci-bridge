import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Set

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .models import RadioState, WebSocketMessage
from .tci_client import TCIClient

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Connected browser clients
browser_clients: Set[WebSocket] = set()

# Current radio state
current_state = RadioState()

# TCI client instance
tci_client: TCIClient = None


async def broadcast_to_clients(message: WebSocketMessage) -> None:
    """Broadcast a message to all connected browser clients."""
    if not browser_clients:
        return

    data = json.dumps(message.model_dump())
    disconnected = set()

    for client in browser_clients:
        try:
            await client.send_text(data)
        except Exception as e:
            logger.warning(f"Failed to send to client: {e}")
            disconnected.add(client)

    # Remove disconnected clients
    browser_clients.difference_update(disconnected)


def on_tci_state_change(state: RadioState) -> None:
    """Callback when TCI state changes."""
    global current_state
    current_state = state

    # Schedule broadcast (we're in sync context, need to use asyncio)
    message = WebSocketMessage(
        type="state_update",
        data=state.model_dump(),
    )
    asyncio.create_task(broadcast_to_clients(message))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    global tci_client

    # Start TCI client
    tci_client = TCIClient(on_state_change=on_tci_state_change)
    await tci_client.start()
    logger.info(f"TCI Bridge started, connecting to {settings.tci_host}:{settings.tci_port}")

    yield

    # Shutdown
    await tci_client.stop()
    logger.info("TCI Bridge stopped")


app = FastAPI(
    title="TCI Bridge",
    description="WebSocket bridge for TCI protocol (Hermes Lite 2 / Thetis)",
    version="0.1.0",
    lifespan=lifespan,
)

# Allow CORS for React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "tci_connected": current_state.connected,
        "tci_server": f"{settings.tci_host}:{settings.tci_port}",
    }


@app.get("/state")
async def get_state():
    """Get current radio state via REST."""
    return current_state.model_dump()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for browser clients."""
    await websocket.accept()
    browser_clients.add(websocket)
    logger.info(f"Browser client connected. Total clients: {len(browser_clients)}")

    try:
        # Send current state immediately
        message = WebSocketMessage(
            type="state_update",
            data=current_state.model_dump(),
        )
        await websocket.send_text(json.dumps(message.model_dump()))

        # Keep connection alive and handle any incoming messages
        while True:
            try:
                # We don't expect messages from clients, but need to keep connection alive
                data = await websocket.receive_text()
                logger.debug(f"Received from browser: {data}")
            except WebSocketDisconnect:
                break

    finally:
        browser_clients.discard(websocket)
        logger.info(f"Browser client disconnected. Total clients: {len(browser_clients)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.server_host,
        port=settings.server_port,
        reload=True,
    )
