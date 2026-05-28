from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_interval_secs: int = 300
    balance: float = 10000.0
    risk_pct: float = 1.0
    min_signal_score: int = 75
    default_sl_pips: int = 30
    default_tp_pips: int = 60
    max_open_trades: int = 3
    daily_loss_limit: float = 3.0
    db_path: str = "tradebot.db"

    class Config:
        env_file = Path(".env")
        env_file_encoding = "utf-8"


settings = Settings()
