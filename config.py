"""Configuration settings for the Flask application."""

# Flask app configuration
DEBUG = True
SECRET_KEY = 'your-secret-key-change-in-production'
FLASK_ENV = 'development'

# Binance API configuration
BINANCE_API_BASE = 'https://api.binance.com/api/v3'
BINANCE_WS_BASE = 'wss://stream.binance.com:9443/ws'

# Trading configuration
DEFAULT_PAIRS = ['DOGEUSDT', 'PEPEUSD', 'SHIBUSD', 'ETHUSDT', 'BTCUSDT']
CANDLE_INTERVAL = '1m'
CANDLE_LIMIT = 100

# Analysis configuration
RSI_PERIOD = 14
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
EMA_SHORT = 9
EMA_LONG = 21
VOLUME_SPIKE_THRESHOLD = 1.5  # 50% above average

# WebSocket configuration
WS_RECONNECT_INTERVAL = 5  # seconds
WS_MAX_RETRIES = 5
