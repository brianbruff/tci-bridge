# ACOM 1200S Amplifier Integration PRD

## Executive Summary

This PRD outlines the integration of the ACOM 1200S linear amplifier with the TCI Bridge application. The integration will enable:

1. **Automatic Band Switching**: The TCI Bridge will send band change commands to the ACOM 1200S when the radio changes frequency, ensuring the amplifier is always on the correct band.
2. **Telemetry Display**: Forward power, reflected power, SWR, temperature, and other amplifier parameters will be displayed in the TCI Bridge UI.

## Background

### Current State

The TCI Bridge currently:
- Connects to a TCI-compliant radio (e.g., Thetis/Hermes-Lite 2) via WebSocket
- Receives frequency, mode, and VFO information from the radio
- Calculates and displays the current amateur band based on frequency
- Broadcasts state updates to connected browser clients

### Problem Statement

Amateur radio operators using the ACOM 1200S amplifier with TCI-capable radios must currently:
- Manually switch amplifier bands when changing radio frequency
- Monitor amplifier parameters on the amplifier's physical display
- Risk operating with mismatched band settings (potential damage or poor performance)

### ACOM 1200S Protocol Overview

The ACOM 1200S communicates via RS-232 serial interface:
- **Baud Rate**: 9600 bps, 8N1
- **Connector**: DB-15 female on amplifier rear panel
- **Protocol**: S-series proprietary binary/hex protocol (shared with ACOM 600S, 700S)

**Available Telemetry:**
- Forward power (peak)
- Reflected power
- SWR (calculated or reported)
- Exhaust air temperature
- Cooling fan level
- Operating band
- Fault/protection status

**Control Capabilities:**
- Band selection
- Operate/Standby mode
- Power output adjustment

## Objectives

### Primary Goals

1. **Automatic Band Switching**
   - When TCI Bridge detects a band change from the radio, automatically command the ACOM 1200S to switch to the corresponding band
   - Support all amateur bands: 160m, 80m, 60m, 40m, 30m, 20m, 17m, 15m, 12m, 10m, 6m

2. **Real-time Telemetry Display**
   - Display forward power (watts)
   - Display reflected power (watts)
   - Display SWR
   - Display exhaust temperature
   - Display amplifier operating state (Operate/Standby/Fault)

### Secondary Goals

1. **Amplifier Control Panel**
   - Toggle Operate/Standby mode from the UI
   - Visual indication of amplifier connection status

2. **Protection Alerts**
   - Display warnings when SWR exceeds threshold
   - Display warnings when temperature exceeds threshold
   - Log fault events

## Technical Approach

### Architecture Overview

```mermaid
flowchart LR
    subgraph Radio
        TCI[TCI Radio<br/>Thetis]
    end

    subgraph Bridge["TCI Bridge (Python)"]
        TCIClient[TCI Client]
        ACOMClient[ACOM Client]
        WSServer[WebSocket Server]
    end

    subgraph Amplifier
        ACOM[ACOM 1200S]
    end

    subgraph UI
        Browser[Browser<br/>React]
    end

    TCI <-->|WebSocket<br/>Port 40001| TCIClient
    ACOMClient <-->|RS-232<br/>9600 8N1| ACOM
    WSServer <-->|WebSocket<br/>Port 8080| Browser

    TCIClient --> WSServer
    ACOMClient --> WSServer
    TCIClient -.->|Band Change| ACOMClient
```

### Data Flow

```mermaid
sequenceDiagram
    participant Radio as TCI Radio
    participant Bridge as TCI Bridge
    participant ACOM as ACOM 1200S
    participant UI as Browser UI

    Radio->>Bridge: Frequency change (14.200 MHz)
    Bridge->>Bridge: Calculate band (20m)
    Bridge->>ACOM: Set band command (20m)
    ACOM->>Bridge: Acknowledge
    Bridge->>UI: State update (freq, band)

    loop Every 500ms
        Bridge->>ACOM: Status request
        ACOM->>Bridge: Telemetry (power, SWR, temp)
        Bridge->>UI: ACOM status update
    end
```

### Backend Implementation

#### New Module: `src/acom_client.py`

A new module will handle ACOM 1200S communication:

```python
class ACOMClient:
    """Client for ACOM 1200S amplifier communication."""

    async def connect(self, port: str, baudrate: int = 9600) -> None:
        """Open serial connection to amplifier."""

    async def disconnect(self) -> None:
        """Close serial connection."""

    async def set_band(self, band: str) -> bool:
        """Command amplifier to switch to specified band."""

    async def get_status(self) -> ACOMStatus:
        """Request current amplifier status/telemetry."""

    async def set_operate(self, enabled: bool) -> bool:
        """Set amplifier to Operate or Standby mode."""
```

#### New Model: `ACOMStatus`

```python
class ACOMStatus(BaseModel):
    """ACOM 1200S amplifier status."""
    connected: bool = False
    band: str | None = None
    forward_power: float | None = None      # Watts
    reflected_power: float | None = None    # Watts
    swr: float | None = None
    temperature: float | None = None        # Celsius
    fan_level: int | None = None            # 0-100%
    operate_mode: bool = False              # True=Operate, False=Standby
    fault: str | None = None                # Fault description if any
```

#### Configuration Extensions

New environment variables:

```
TCI_BRIDGE_ACOM_ENABLED=true
TCI_BRIDGE_ACOM_PORT=/dev/ttyUSB0       # Linux
TCI_BRIDGE_ACOM_PORT=COM3               # Windows
TCI_BRIDGE_ACOM_BAUDRATE=9600
TCI_BRIDGE_ACOM_POLL_INTERVAL=0.5       # Telemetry poll interval (seconds)
```

#### Integration with Main Application

1. **Band Change Hook**: When `RadioState.band` changes, trigger `ACOMClient.set_band()`
2. **Telemetry Polling**: Periodically poll amplifier status and include in state broadcasts
3. **WebSocket Messages**: New message type `acom_status` for amplifier updates

### Frontend Implementation

#### New Component: `AmplifierPanel.tsx`

Display amplifier telemetry in the UI:

```mermaid
block-beta
    columns 3

    block:header:3
        title["ACOM 1200S"]
        space
        status["● Connected"]
    end

    block:power:1
        fwdLabel["Forward Power"]
        fwdBar["████████░░░"]
        fwdValue["850 W"]
    end

    block:reflected:1
        refLabel["Reflected"]
        refBar["██░░░░░░░░░"]
        refValue["45 W"]
    end

    block:swr:1
        swrLabel["SWR"]
        space
        swrValue["1.2:1"]
    end

    block:temp:1
        tempLabel["Temperature"]
        space
        tempValue["42°C"]
    end

    block:band:1
        bandLabel["Band"]
        space
        bandValue["20m"]
    end

    block:mode:1
        modeLabel["Mode"]
        space
        modeValue["OPERATE"]
    end
```

**UI Wireframe:**

| Section | Content |
|---------|---------|
| Header | "ACOM 1200S" title + connection status indicator (green/red dot) |
| Row 1 | Forward Power (bar graph + value), Reflected Power (bar graph + value), SWR |
| Row 2 | Temperature, Band, Operating Mode (Operate/Standby toggle) |

**Power Meter Bar Graphs:**
- Forward power: 0-1500W scale with color gradient (green → yellow → red)
- Reflected power: 0-200W scale
- SWR indicator with color coding

**Status Indicators:**
- Connection status (green/red dot)
- Operating mode (Operate/Standby toggle)
- Fault status with alert styling

#### Updated Types

```typescript
type ACOMStatus = {
  connected: boolean;
  band: string | null;
  forward_power: number | null;
  reflected_power: number | null;
  swr: number | null;
  temperature: number | null;
  fan_level: number | null;
  operate_mode: boolean;
  fault: string | null;
}

type WebSocketMessage = {
  type: "state_update" | "acom_status" | "connection_status" | "error";
  data: RadioState | ACOMStatus;
}
```

### Protocol Implementation Details

#### ACOM S-Series Protocol

Based on available documentation and the ACOM 600S protocol specification (which the 1200S shares):

**Message Format:**
- Messages are typically hex-encoded binary packets
- Include header, command byte, data bytes, and checksum
- Response includes status bytes with telemetry data

**Key Commands (to be verified with ACOM documentation):**
- Band change command
- Status request command
- Mode (Operate/Standby) command

**Resources:**
- [ACOM 600S Serial Port Protocol V1.1](https://static.dxengineering.com/global/images/technicalarticles/aom-600s_it.pdf)
- [ACOM-Controller GitHub Project](https://github.com/bjornekelund/ACOM-Controller) - Reference implementation

### Fallback: CAT-Based Band Switching

If direct serial control proves problematic, an alternative approach uses the amplifier's built-in CAT interface:
- ACOM 1200S can monitor Kenwood CAT protocol
- Could relay frequency info via CAT for automatic band detection
- Less control but simpler integration

## Implementation Plan

```mermaid
gantt
    title ACOM 1200S Integration Phases
    dateFormat X
    axisFormat %s

    section Phase 1
    Serial library setup           :p1a, 0, 1
    ACOMClient connect/disconnect  :p1b, 1, 2
    Basic status polling           :p1c, 2, 3
    Configuration                  :p1d, 3, 4
    Unit tests                     :p1e, 4, 5

    section Phase 2
    Band change command            :p2a, 5, 6
    RadioState band hook           :p2b, 6, 7
    Band mismatch detection        :p2c, 7, 8
    Integration tests              :p2d, 8, 9

    section Phase 3
    AmplifierPanel component       :p3a, 9, 10
    Power meter bar graphs         :p3b, 10, 11
    WebSocket ACOM handling        :p3c, 11, 12
    UI styling                     :p3d, 12, 13

    section Phase 4
    Operate/Standby toggle         :p4a, 13, 14
    Control commands backend       :p4b, 14, 15
    Protection alerts              :p4c, 15, 16
    E2E testing                    :p4d, 16, 17

    section Phase 5
    Error handling                 :p5a, 17, 18
    Documentation                  :p5b, 18, 19
    Edge cases                     :p5c, 19, 20
```

### Phase 1: Serial Communication Foundation

**Tasks:**
1. Set up serial communication library (`pyserial` or `aioserial`)
2. Implement `ACOMClient` class with connect/disconnect
3. Implement basic status polling
4. Add configuration for serial port settings
5. Unit tests for serial communication

### Phase 2: Band Switching Integration

**Tasks:**
1. Implement band change command in `ACOMClient`
2. Hook band changes from `RadioState` to trigger amplifier commands
3. Add band mismatch detection and logging
4. Integration tests with mock serial device

### Phase 3: Telemetry Display

**Tasks:**
1. Design and implement `AmplifierPanel` React component
2. Add power meter bar graph components
3. Implement WebSocket message handling for ACOM status
4. Style components to match existing UI theme

### Phase 4: Control Features

**Tasks:**
1. Add Operate/Standby toggle button
2. Implement control commands in backend
3. Add protection alerts and notifications
4. End-to-end testing with physical amplifier

### Phase 5: Polish and Documentation

**Tasks:**
1. Error handling and recovery
2. Configuration documentation
3. User guide for setup
4. Handle edge cases (disconnection, timeouts, etc.)

## Dependencies

### Python Backend
- `pyserial` or `aioserial` - Serial port communication
- Existing: `fastapi`, `websockets`, `pydantic`

### React Frontend
- No new dependencies expected
- Uses existing component patterns

### Hardware
- USB-to-RS232 adapter (FTDI chipset recommended)
- DB-15 to DB-9 serial cable or custom cable
- ACOM 1200S amplifier for testing

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Protocol documentation incomplete | High | Reference ACOM-Controller open source project; contact ACOM support |
| Serial timing issues | Medium | Implement robust retry logic and timeouts |
| Band switching latency | Medium | Optimize polling interval; pre-calculate band changes |
| USB-serial adapter compatibility | Low | Recommend FTDI chipset; document known-good adapters |
| Amplifier in fault state | Low | Handle gracefully with clear UI indication |

## Success Criteria

1. Amplifier band automatically tracks radio frequency within 500ms
2. Power/SWR/temperature readings update at least 2x per second
3. UI displays all telemetry values accurately
4. System handles disconnection and reconnection gracefully
5. No amplifier faults caused by band mismatch

## Open Questions

1. **Protocol Details**: Need to obtain or reverse-engineer exact command format for band switching
2. **Polling vs Events**: Does ACOM 1200S support unsolicited status updates, or must we poll?
3. **Multiple Amplifiers**: Future support for multiple amplifiers or antenna switching?
4. **Safety Interlocks**: Should we prevent transmit if band mismatch detected?

## References

- [ACOM 1200S User Manual (August 2024)](https://www.acom-bg.com/sites/default/files/manuals/ACOM%201200S%20User%20Manual%20GB%2008_2024.pdf)
- [ACOM 600S Serial Port Protocol V1.1](https://static.dxengineering.com/global/images/technicalarticles/aom-600s_it.pdf)
- [ACOM-Controller GitHub](https://github.com/bjornekelund/ACOM-Controller)
- [ACOM Director Classic](https://www.m0yom.co.uk/acom-director/)
- [ACOM eBox User Manual](https://www.funkelektronik.eu/WebRoot/epagesDE/Shops/funkelektronik/6699/9146/89F0/B4BC/807F/0A0C/0596/FB55/ACOM_eBox_User_Manual_GB_10_2021.pdf)
