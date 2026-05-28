# TradeBot

Backend de trading con FastAPI, soporte para MetaTrader 5 y Deriv, análisis técnico básico, gestión de riesgo y persistencia en SQLite.

## Estructura

- `main.py` — servidor FastAPI y endpoints.
- `config.py` — configuración y variables de entorno.
- `models.py` — esquemas Pydantic.
- `broker/` — integración con brokers.
- `bot/` — bot manager y ciclo de ejecución.
- `ai/` — análisis de mercado.
- `risk/` — cálculo de tamaño de posición y validación de pérdidas.
- `db/` — persistencia de trades en SQLite.

## Instalación

1. Copia `.env.example` a `.env` y ajusta las variables.
2. Crea un entorno virtual e instala dependencias:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Inicia la app:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## Endpoints principales

- `GET /status` — estado del bot, conexión y datos de trading.
- `GET /analysis` — análisis de mercado simulado.
- `GET /signals` — señales activas generadas.
- `GET /trades/open` — trades abiertos.
- `GET /trades/history?hours=48` — historial de trades.
- `POST /bot/start` — inicia el bot.
- `POST /bot/stop` — detiene el bot.
- `POST /bot/scan` — fuerza un escaneo de mercado inmediato.
- `POST /bot/config` — actualiza configuración del bot.
- `POST /broker/connect/mt5` — conecta a MetaTrader 5.
- `POST /broker/connect/deriv` — conecta a Deriv.

## Notas

- MetaTrader 5 sólo funciona en Windows con MT5 instalado.
- El trading real es simulado y los pedidos son placeholders; requiere integración adicional para ejecución en vivo.
- Usa siempre cuentas demo antes de probar en real.

## Empaquetado Android (APK)

Se añadió soporte PWA básico y un archivo `capacitor.config.json` para facilitar empaquetado con Capacitor.

Pasos resumidos:

1. Instala Node.js y Capacitor CLI:

```bash
npm install -g @capacitor/cli
```
2. Desde la raíz del proyecto inicializa Capacitor si es necesario:

```bash
npx cap init
```
3. Verifica que `capacitor.config.json` apunta a `webDir: "ui"` (ya configurado).
4. Construye/coloca los archivos estáticos en `ui/` y copia a la plataforma:

```bash
npx cap add android
npx cap copy
npx cap open android
```
5. Abre Android Studio y genera el APK desde el proyecto Android.

Nota: también se incluye `ui/manifest.json` y `ui/service-worker.js` para PWA; esto permite instalar la web como app en Android sin generar un APK si prefieres esa ruta.

### Windows quick script

There's a helper PowerShell script at `scripts/build-android.ps1` that runs Capacitor init/add/copy and opens Android Studio. Use PowerShell and run from the project root:

```powershell
.\scripts\build-android.ps1
```

Notes:
- Ensure Node.js and npm are installed.
- Ensure Android Studio & Android SDK are installed and `JAVA_HOME`/`ANDROID_HOME` configured.
