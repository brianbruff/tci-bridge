# TCI Bridge

A web application that connects to a TCI (Transceiver Control Interface) server (like Thetis for Hermes Lite 2) and displays the current band, frequency, and mode in real-time.

## Architecture

```
┌─────────────┐     WebSocket      ┌──────────────────┐     WebSocket     ┌─────────────┐
│   Thetis    │ ←─────────────────→│  Python Backend  │ ←────────────────→│   Browser   │
│ (TCI Server)│    Port 40001      │   (FastAPI)      │    Port 8080      │   (React)   │
└─────────────┘                    └──────────────────┘                   └─────────────┘
```

The Python backend acts as a bridge between the TCI server and web browsers, parsing TCI protocol messages and broadcasting state updates to connected clients.

## Prerequisites

- Python 3.11+
- Poetry (Python package manager)
- Node.js 18+ and npm

## Setup

### 1. Configure Thetis TCI Server

In Thetis:
1. Go to **Setup** → **Serial/Network/Midi CAT** → **Network** tab
2. In the **TCI Server** section:
   - Enter `127.0.0.1:40001` in the Bind IP:Port field
   - Check **Server Running**

### 2. Backend Setup

```bash
cd backend
poetry install
cp .env.example .env
# Edit .env if needed to match your TCI server settings
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
# Edit .env if backend is not on localhost:8080
```

## Running

### Start the Backend

```bash
cd backend
poetry run uvicorn src.main:app --host 0.0.0.0 --port 8080 --reload
```

### Start the Frontend (Development)

```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in your browser.

## Configuration

### Backend Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TCI_BRIDGE_TCI_HOST` | `127.0.0.1` | TCI server hostname |
| `TCI_BRIDGE_TCI_PORT` | `40001` | TCI server port |
| `TCI_BRIDGE_SERVER_HOST` | `0.0.0.0` | Backend server bind address |
| `TCI_BRIDGE_SERVER_PORT` | `8080` | Backend server port |
| `TCI_BRIDGE_TCI_RECONNECT_DELAY` | `5.0` | Seconds between reconnection attempts |

### Frontend Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_WS_URL` | `ws://localhost:8080/ws` | Backend WebSocket URL |

## TCI Protocol Reference

This application listens for the following TCI commands:

| Command | Format | Description |
|---------|--------|-------------|
| `vfo` | `vfo:rx,channel,frequency;` | VFO frequency in Hz |
| `modulation` | `modulation:rx,MODE;` | Operating mode (USB, LSB, CW, etc.) |
| `dds` | `dds:rx,frequency;` | Center frequency |
| `device` | `device:name;` | Radio device name |
| `protocol` | `protocol:name,version;` | Protocol version |

## API Endpoints

- `GET /` - Health check
- `GET /state` - Current radio state (REST)
- `WS /ws` - WebSocket for real-time updates

## License

MIT
