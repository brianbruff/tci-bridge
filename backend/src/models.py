from pydantic import BaseModel
from typing import Optional


class RadioState(BaseModel):
    """Current state of the radio as received from TCI."""

    connected: bool = False
    device: Optional[str] = None
    protocol_version: Optional[str] = None

    # VFO A frequency in Hz
    vfo_a_frequency: Optional[int] = None
    # VFO B frequency in Hz
    vfo_b_frequency: Optional[int] = None
    # Current mode (USB, LSB, CW, AM, FM, etc.)
    mode: Optional[str] = None
    # Center frequency (DDS) in Hz
    dds_frequency: Optional[int] = None

    # Derived fields
    band: Optional[str] = None

    def get_band(self, frequency_hz: Optional[int]) -> Optional[str]:
        """Determine amateur radio band from frequency."""
        if frequency_hz is None:
            return None

        freq_mhz = frequency_hz / 1_000_000

        bands = [
            (1.8, 2.0, "160m"),
            (3.5, 4.0, "80m"),
            (5.3, 5.4, "60m"),
            (7.0, 7.3, "40m"),
            (10.1, 10.15, "30m"),
            (14.0, 14.35, "20m"),
            (18.068, 18.168, "17m"),
            (21.0, 21.45, "15m"),
            (24.89, 24.99, "12m"),
            (28.0, 29.7, "10m"),
            (50.0, 54.0, "6m"),
            (144.0, 148.0, "2m"),
            (420.0, 450.0, "70cm"),
        ]

        for low, high, band_name in bands:
            if low <= freq_mhz <= high:
                return band_name

        return "OOB"  # Out of band

    def update_band(self) -> None:
        """Update the band field based on VFO A frequency."""
        self.band = self.get_band(self.vfo_a_frequency)


class WebSocketMessage(BaseModel):
    """Message sent to browser clients."""

    type: str  # "state_update", "connection_status", "error"
    data: dict
