from datetime import datetime
from pydantic import BaseModel, Field


class MT5Credentials(BaseModel):
    login: int
    password: str
    server: str


class DerivCredentials(BaseModel):
    token: str


class BotConfig(BaseModel):
    bot_interval_secs: int = Field(default=300, ge=1)
    risk_pct: float = Field(default=1.0, ge=0.0, le=100.0)
    min_signal_score: int = Field(default=75, ge=0, le=100)
    default_sl_pips: int = Field(default=30, ge=1)
    default_tp_pips: int = Field(default=60, ge=1)
    max_open_trades: int = Field(default=3, ge=0)
    daily_loss_limit: float = Field(default=3.0, ge=0.0)


class Signal(BaseModel):
    symbol: str
    direction: str
    score: int
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TradeRecord(BaseModel):
    id: int | None = None
    symbol: str
    direction: str
    volume: float
    entry_price: float
    stop_loss: float | None = None
    take_profit: float | None = None
    opened_at: datetime = Field(default_factory=datetime.utcnow)
    closed_at: datetime | None = None
    profit: float | None = None


class LogEntry(BaseModel):
    id: int | None = None
    message: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class StatusResponse(BaseModel):
    bot_running: bool
    connected_mt5: bool
    connected_deriv: bool
    open_trades: list[TradeRecord]
    trade_history: list[TradeRecord]
    active_signals: list[Signal]
    config: BotConfig
    logs: list[LogEntry] = []

class TradeCloseRequest(BaseModel):
    id: int
    profit: float | None = None
