import asyncio
import logging
from typing import Callable, Optional

import websockets
from websockets.client import WebSocketClientProtocol

from .config import settings
from .models import RadioState

logger = logging.getLogger(__name__)


class TCIClient:
    """WebSocket client for connecting to TCI server (Thetis)."""

    def __init__(self, on_state_change: Callable[[RadioState], None]):
        self.on_state_change = on_state_change
        self.state = RadioState()
        self._ws: Optional[WebSocketClientProtocol] = None
        self._running = False
        self._task: Optional[asyncio.Task] = None

    @property
    def uri(self) -> str:
        return f"ws://{settings.tci_host}:{settings.tci_port}"

    async def start(self) -> None:
        """Start the TCI client connection loop."""
        self._running = True
        self._task = asyncio.create_task(self._connection_loop())

    async def stop(self) -> None:
        """Stop the TCI client."""
        self._running = False
        if self._ws:
            await self._ws.close()
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _connection_loop(self) -> None:
        """Main connection loop with automatic reconnection."""
        while self._running:
            try:
                logger.info(f"Connecting to TCI server at {self.uri}")
                async with websockets.connect(self.uri) as ws:
                    self._ws = ws
                    self.state.connected = True
                    self._notify_state_change()
                    logger.info("Connected to TCI server")

                    await self._message_loop(ws)

            except websockets.ConnectionClosed as e:
                logger.warning(f"TCI connection closed: {e}")
            except ConnectionRefusedError:
                logger.warning(f"TCI connection refused at {self.uri}")
            except Exception as e:
                logger.error(f"TCI connection error: {e}")

            # Update state to disconnected
            self.state.connected = False
            self._notify_state_change()
            self._ws = None

            if self._running:
                logger.info(f"Reconnecting in {settings.tci_reconnect_delay}s...")
                await asyncio.sleep(settings.tci_reconnect_delay)

    async def _message_loop(self, ws: WebSocketClientProtocol) -> None:
        """Process incoming TCI messages."""
        async for message in ws:
            if isinstance(message, bytes):
                message = message.decode("utf-8")

            logger.debug(f"TCI received: {message}")
            self._parse_message(message)

    def _parse_message(self, message: str) -> None:
        """Parse a TCI protocol message and update state.

        TCI message format: command:arg1,arg2,...;
        Multiple commands can be in one message, separated by ;
        """
        # Split multiple commands
        commands = message.strip().split(";")

        state_changed = False

        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue

            # Split command and arguments
            if ":" in cmd:
                command, args_str = cmd.split(":", 1)
                args = [a.strip() for a in args_str.split(",")]
            else:
                command = cmd
                args = []

            command = command.lower()

            # Parse specific commands
            if command == "protocol":
                # protocol:Thetis,1.8;
                if args:
                    self.state.protocol_version = args[0] if len(args) == 1 else ",".join(args)
                    state_changed = True

            elif command == "device":
                # device:HermesLite2;
                if args:
                    self.state.device = args[0]
                    state_changed = True

            elif command == "vfo":
                # vfo:rx,channel,frequency; (frequency in Hz)
                # rx: 0 or 1 (receiver number)
                # channel: 0 for VFO-A, 1 for VFO-B
                if len(args) >= 3:
                    try:
                        rx = int(args[0])
                        channel = int(args[1])
                        frequency = int(args[2])

                        # Only track RX0 (main receiver) for now
                        if rx == 0:
                            if channel == 0:
                                self.state.vfo_a_frequency = frequency
                                self.state.update_band()
                            elif channel == 1:
                                self.state.vfo_b_frequency = frequency
                            state_changed = True
                    except ValueError:
                        logger.warning(f"Invalid VFO args: {args}")

            elif command == "dds":
                # dds:rx,frequency;
                if len(args) >= 2:
                    try:
                        rx = int(args[0])
                        frequency = int(args[1])
                        if rx == 0:
                            self.state.dds_frequency = frequency
                            state_changed = True
                    except ValueError:
                        logger.warning(f"Invalid DDS args: {args}")

            elif command == "modulation":
                # modulation:rx,MODE;
                if len(args) >= 2:
                    try:
                        rx = int(args[0])
                        mode = args[1].upper()
                        if rx == 0:
                            self.state.mode = mode
                            state_changed = True
                    except (ValueError, IndexError):
                        logger.warning(f"Invalid modulation args: {args}")

            elif command == "ready":
                # Server is ready
                logger.info("TCI server ready")
                state_changed = True

        if state_changed:
            self._notify_state_change()

    def _notify_state_change(self) -> None:
        """Notify listeners of state change."""
        self.on_state_change(self.state)
