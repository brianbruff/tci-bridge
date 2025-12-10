from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # TCI Server connection (Thetis)
    tci_host: str = "127.0.0.1"
    tci_port: int = 40001

    # WebSocket server for browser clients
    server_host: str = "0.0.0.0"
    server_port: int = 8080

    # Reconnection settings
    tci_reconnect_delay: float = 5.0

    class Config:
        env_file = ".env"
        env_prefix = "TCI_BRIDGE_"


settings = Settings()
