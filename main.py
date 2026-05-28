from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from config import settings
from models import (
    BotConfig,
    DerivCredentials,
    MT5Credentials,
    StatusResponse,
    TradeCloseRequest,
)
from broker.mt5_client import MT5Client
from broker.deriv_client import DerivClient
from ai.analyzer import MarketAnalyzer
from risk.manager import RiskManager
from db.database import Database
from bot.manager import BotManager
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="TradeBot", version="0.1.0")

mt5_client = MT5Client()
deriv_client = DerivClient()
analyzer = MarketAnalyzer()
risk_manager = RiskManager(settings)
database = Database(settings.db_path)
bot_manager = BotManager(
    settings=settings,
    analyzer=analyzer,
    risk_manager=risk_manager,
    mt5_client=mt5_client,
    deriv_client=deriv_client,
    database=database,
)

# mount UI
from fastapi.responses import FileResponse

# serve UI under /ui to avoid overriding API routes
app.mount("/ui", StaticFiles(directory="ui", html=True), name="ui")


@app.get("/", include_in_schema=False)
def root_index():
    return FileResponse("ui/index.html")


@app.get("/logs_admin.html", include_in_schema=False)
def logs_admin_page():
    return FileResponse("ui/logs_admin.html")


@app.get('/service-worker.js', include_in_schema=False)
def service_worker():
    return FileResponse('ui/service-worker.js')


@app.get('/manifest.json', include_in_schema=False)
def manifest():
    return FileResponse('ui/manifest.json')


@app.on_event("startup")
def startup_event():
    database.initialize()
    bot_manager.load_state()


@app.on_event("shutdown")
def shutdown_event():
    bot_manager.stop()
    database.close()


@app.get("/status", response_model=StatusResponse)
def get_status():
    open_trades = database.fetch_open_trades()
    trade_history = database.fetch_trade_history()
    logs = database.fetch_logs(100)
    return StatusResponse(
        bot_running=bot_manager.running,
        connected_mt5=mt5_client.is_connected,
        connected_deriv=deriv_client.is_connected,
        open_trades=open_trades,
        trade_history=trade_history,
        active_signals=bot_manager.active_signals,
        config=bot_manager.current_config,
        # include logs as list of dicts compatible with LogEntry
        logs=[{
            "id": l.get("id"),
            "message": l.get("message"),
            "created_at": l.get("created_at"),
        } for l in logs],
    )


@app.get("/analysis")
def get_analysis():
    return analyzer.analyze_market()


@app.get("/signals")
def get_signals():
    return {"signals": [signal.model_dump() for signal in bot_manager.active_signals]}


@app.get("/trades/open")
def get_open_trades():
    return {"open_trades": [trade.model_dump() for trade in database.fetch_open_trades()]}


@app.get("/trades/history")
def get_trade_history(hours: int = 48):
    return {"history": [trade.model_dump() for trade in database.fetch_trade_history(hours)]}


@app.post("/bot/start")
def start_bot():
    success, message = bot_manager.start()
    status_code = 200 if success else 400
    return JSONResponse(status_code=status_code, content={"message": message, "bot_running": bot_manager.running})


@app.post("/bot/stop")
def stop_bot():
    success, message = bot_manager.stop()
    status_code = 200 if success else 400
    return JSONResponse(status_code=status_code, content={"message": message, "bot_running": bot_manager.running})


@app.post("/bot/config")
def update_bot_config(config: BotConfig):
    bot_manager.update_config(config)
    return {"message": "Bot configuration updated", "config": bot_manager.current_config.model_dump()}


@app.post("/bot/scan")
async def scan_market():
    await bot_manager.scan_market()
    return {"message": "Market scanned", "signals": [signal.model_dump() for signal in bot_manager.active_signals]}


@app.post("/broker/connect/mt5")
def connect_mt5(credentials: MT5Credentials):
    success, error = mt5_client.connect(credentials)
    if not success:
        return JSONResponse(status_code=400, content={"error": error})
    return {"message": "MT5 connected"}


@app.post("/broker/connect/deriv")
def connect_deriv(credentials: DerivCredentials):
    success, error = deriv_client.connect(credentials)
    if not success:
        return JSONResponse(status_code=400, content={"error": error})
    return {"message": "Deriv connected"}



@app.post("/broker/test_order")
def test_order(broker: str, symbol: str = "EURUSD", volume: float = 0.01, direction: str = "buy"):
    broker = (broker or "").lower()
    if broker == "mt5":
        result = mt5_client.place_order(symbol=symbol, volume=volume, direction=direction, sl=0.0, tp=0.0)
    elif broker == "deriv":
        result = deriv_client.place_order(symbol=symbol, volume=volume, direction=direction, sl=0.0, tp=0.0)
    else:
        return JSONResponse(status_code=400, content={"error": "Unknown broker"})
    # persist broker result as log
    try:
        database.save_log(f"Test order {broker} result={result}")
    except Exception:
        pass
    return {"result": result}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.send_json({
                "status": "connected",
                "bot_running": bot_manager.running,
                "open_trades": len(bot_manager.open_trades),
            })
            await websocket.receive_text()
    except WebSocketDisconnect:
        return

@app.post("/trades/close")
def close_trade(request: TradeCloseRequest):
    success, message, broker_result = bot_manager.close_trade(request.id, request.profit)
    status_code = 200 if success else 400
    content = {"message": message}
    if broker_result is not None:
        content["broker_result"] = broker_result
    return JSONResponse(status_code=status_code, content=content)


@app.get("/logs")
def get_logs(limit: int = 100):
    logs = database.fetch_logs(limit)
    return {"logs": logs}


@app.get("/logs/export")
def export_logs(limit: int = 100):
    logs = database.fetch_logs(limit)
    # build CSV
    lines = ["id,created_at,message"]
    for l in logs:
        # escape quotes and commas in message
        msg = (l.get("message") or "").replace('"', '""')
        lines.append(f'{l.get("id")},"{l.get("created_at")}","{msg}"')
    csv_text = "\n".join(lines)
    return JSONResponse(status_code=200, content=csv_text)
