# TCI Bridge

A web application that connects to a TCI (Transceiver Control Interface) server (like Thetis for Hermes Lite 2) and displays the current band, frequency, and mode in real-time.

![TCI Bridge Screenshot](docs/screenshot.png)

## Architecture

```mermaid
flowchart LR
    subgraph Remote["Remote Machine"]
        Thetis["Thetis\n(TCI Server)"]
    end

    subgraph Local["Local Machine"]
        Backend["Python Backend\n(FastAPI)"]
        Browser["Browser\n(React)"]
    end

    Thetis <-->|"WebSocket\nPort 40001"| Backend
    Backend <-->|"WebSocket\nPort 8080"| Browser
```

The Python backend acts as a bridge between the TCI server and web browsers, parsing TCI protocol messages and broadcasting state updates to connected clients.

## Data Flow

```mermaid
sequenceDiagram
    participant Thetis as Thetis (TCI Server)
    participant Backend as Python Backend
    participant Browser as React Frontend

    Backend->>Thetis: Connect WebSocket
    Thetis-->>Backend: protocol:Thetis,1.8;
    Thetis-->>Backend: device:HermesLite;
    Thetis-->>Backend: vfo:0,0,14195000;
    Thetis-->>Backend: modulation:0,USB;

    Browser->>Backend: Connect WebSocket
    Backend-->>Browser: state_update (JSON)

    loop Real-time Updates
        Thetis-->>Backend: vfo:0,0,28488000;
        Backend-->>Browser: state_update (JSON)
    end
```

## Prerequisites

- Python 3.11+
- Poetry (Python package manager)
- Node.js 18+ and npm

## Setup

### 1. Configure Thetis TCI Server

In Thetis:
1. Go to **Setup** → **Serial/Network/Midi CAT** → **Network** tab
2. In the **TCI Server** section:
   - Enter `0.0.0.0:40001` in the Bind IP:Port field (to allow remote connections)
   - Check **Server Running**

### 2. Backend Setup

```bash
cd backend
poetry install
cp .env.example .env
# Edit .env to set your TCI server IP address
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

```mermaid
classDiagram
    class TCIMessage {
        +String command
        +String[] arguments
        +parse(message: String)
    }

    class RadioState {
        +boolean connected
        +String device
        +int vfo_a_frequency
        +int vfo_b_frequency
        +String mode
        +String band
    }

    TCIMessage --> RadioState : updates
```

This application listens for the following TCI commands:

| Command | Format | Description |
|---------|--------|-------------|
| `vfo` | `vfo:rx,channel,frequency;` | VFO frequency in Hz |
| `modulation` | `modulation:rx,MODE;` | Operating mode (USB, LSB, CW, etc.) |
| `dds` | `dds:rx,frequency;` | Center frequency |
| `device` | `device:name;` | Radio device name |
| `protocol` | `protocol:name,version;` | Protocol version |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/state` | GET | Current radio state (REST) |
| `/ws` | WebSocket | Real-time updates |
| `/docs` | GET | Swagger API documentation |
| `/redoc` | GET | ReDoc API documentation |

## License

MIT
