# 📊 Binance Meme Coin Tracker - Real-Time Analysis Engine

A production-quality Flask web application that tracks meme coins from Binance in real-time with advanced technical analysis, automated trading signals, and explainable reasoning.

## ✨ Features

### Core Functionality
- ✅ **Real-Time Price Tracking** - WebSocket connection to Binance for live price updates
- ✅ **Multi-Pair Support** - Track any trading pair available on Binance (DOGE/USDT, PEPE/USDT, SHIB/USDT, etc.)
- ✅ **Candle Data Storage** - Stores 1-minute candlestick data for technical analysis
- ✅ **Live Price Charts** - Interactive candlestick charts with real-time updates

### Technical Analysis Engine
- 📈 **RSI (Relative Strength Index)** - 14-period momentum indicator
- 📊 **MACD** - Moving Average Convergence Divergence for trend momentum
- 🎯 **EMA Crossover** - 9-period and 21-period exponential moving averages
- 💪 **Volume Analysis** - Detects volume spikes above average
- 🔄 **Trend Detection** - Classifies trend as Bullish, Bearish, or Sideways
- 💥 **Breakout Detection** - Identifies potential reversals and breakouts

### Trading Signals
- **BUY Signal** - Short-term upside likely (technical indicators align bullish)
- **SELL Signal** - Short-term downside likely (technical indicators align bearish)
- **HOLD Signal** - Uncertain direction or consolidation (mixed signals)
- Each signal includes confidence percentage and detailed reasoning

### User Interface
- 🌙 **Dark Theme** - Modern, eye-friendly dark interface
- 📱 **Responsive Design** - Works seamlessly on desktop, tablet, and mobile
- 💡 **Explainable Analysis** - Clear reasoning for each signal
- 📊 **Live Feed** - Real-time price updates with timestamps
- ⚡ **Low Latency** - Sub-second WebSocket updates

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Modern web browser

### Installation

1. **Extract/Navigate to project directory:**
```bash
cd "Price action binance live"
```

2. **Create a virtual environment (recommended):**
```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

### Running the Application

1. **Start the Flask server:**
```bash
python app.py
```

2. **Open your browser:**
```
http://localhost:5000
```

3. **Select a trading pair** from the dropdown or type to search

4. **Watch the real-time analysis** update every time a new candle closes

---

## 📖 Usage Guide

### Selecting a Trading Pair

1. Click the input field or use `Ctrl+F` / `Cmd+F` to focus
2. Type any coin name or pair (e.g., "DOGE", "PEPE", "ETH")
3. Select from the filtered suggestions
4. Click **Track** or press Enter

### Understanding the Dashboard

#### Price Information Panel
- **Current Price** - Last closing price
- **24h High/Low** - Highest and lowest prices in 24 hours
- **24h Change** - Percent change since last 24 hour open

#### Trading Signal Display
- **Signal Badge** - Large, glowing badge with BUY/SELL/HOLD
- **Confidence** - Percentage certainty of the signal (only for BUY/SELL)
- **Green Glow** - BUY signal (bullish)
- **Red Glow** - SELL signal (bearish)
- **Gray** - HOLD signal (uncertain)

#### Technical Indicators Panel
- **RSI** - Momentum indicator (0-100 scale)
  - > 70: Overbought (potential sell)
  - < 30: Oversold (potential buy)
- **EMA Short (9)** - Short-term trend line
- **EMA Long (21)** - Long-term trend line
- **MACD** - Momentum trend indicator
- **Trend** - Current trend direction
- **Volume Status** - Normal or Spike indicator

#### Analysis Reasoning Panel
- Detailed explanation of why this signal was generated
- Lists all contributing factors and their values
- Helps you understand the trading logic

#### Price Chart
- Interactive line chart of last 20 minutes
- Shows close price, 24h high, and 24h low
- Auto-updates with new candle closes

#### Live Price Feed
- Scrolling list of recent price updates
- Shows price, high, low, and volume for each candle
- Newest updates at the top

### Controls

- **🔄 Refresh Button** - Force recalculation of analysis
- **⏹ Stop Button** - Stop tracking current pair and return to selection
- **Ctrl+F / Cmd+F** - Focus pair input field
- **Ctrl+R / Cmd+R** - Quick refresh analysis

---

## 🔧 How It Works

### 1. Data Collection
The app uses **WebSocket** for real-time price updates from Binance:
- Connects to `wss://stream.binance.com:9443/ws`
- Receives live 1-minute candlestick data
- Falls back to REST polling if WebSocket unavailable

### 2. Data Processing
Raw candle data is processed into OHLCV format:
- **Open** - Opening price
- **High** - Highest price in the period
- **Low** - Lowest price in the period
- **Close** - Closing price
- **Volume** - Trading volume

### 3. Technical Analysis
The `TechnicalAnalyzer` class calculates:

```
RSI = 100 - (100 / (1 + RS))
where RS = Average Gain / Average Loss

MACD = EMA(12) - EMA(26)
Signal = EMA(MACD, 9)
Histogram = MACD - Signal

EMA = Close × (2 / (period + 1)) + EMA_prev × (1 - (2 / (period + 1)))
```

### 4. Signal Generation Logic

The system analyzes 5+ factors:

1. **RSI Threshold** - Overbought/oversold levels
2. **MACD Momentum** - Positive/negative cross signals
3. **EMA Alignment** - Price above/below moving averages
4. **Volume Spikes** - Above-average trading volume
5. **Breakout Detection** - Price breaking support/resistance

**Signal Rules:**
- Each bullish indicator = +1 buy signal
- Each bearish indicator = +1 sell signal
- Compare totals: majority wins (BUY or SELL)
- If tied or no signals: HOLD
- Confidence = (max_signals) / (total_signals)

### 5. Display
Results are sent via **Socket.IO** for real-time updates in the browser.

---

## 📊 Configuration

Edit `config.py` to customize:

```python
# Technical Analysis Parameters
RSI_PERIOD = 14
RSI_OVERBOUGHT = 70
RSI_OVERSOLD = 30
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
EMA_SHORT = 9
EMA_LONG = 21
VOLUME_SPIKE_THRESHOLD = 1.5  # 50% above average

# Default Trading Pairs
DEFAULT_PAIRS = ['DOGEUSDT', 'PEPEUSD', 'SHIBUSD', 'ETHUSDT', 'BTCUSDT']

# Candle Settings
CANDLE_INTERVAL = '1m'  # 1-minute candles
CANDLE_LIMIT = 100      # How many candles to fetch
```

---

## 🎯 Investment Strategy Example

**Typical Trading Scenario:**

1. **BUY Signal Generated**
   - RSI < 30 (oversold)
   - MACD crosses above signal line
   - Price breaks above 20-period high
   - Volume spike detected
   - → Confidence: 75% BUY

2. **Monitor Position**
   - Watch for price targets or stop losses
   - Use analysis reasoning to understand dynamics
   - Consider taking partial profits on news/spikes

3. **Exit Strategy**
   - SELL signal when indicators flip
   - Technical support breaks
   - Or predetermined profit target hit
   - → Consider selling 50% and holding 50% for larger move

⚠️ **DISCLAIMER**: This is educational analysis only. Always:
- Do your own research (DYOR)
- Start with small positions
- Use stop losses
- Never invest more than you can afford to lose
- Consider broader market conditions, not just this tool

---

## 🚨 Troubleshooting

### WebSocket Connection Issues
If live updates stop working:
1. Check internet connection
2. App automatically falls back to REST polling
3. Polls every 2 seconds if WebSocket unavailable
4. Check browser console (F12) for errors

### No Pairs Loading
1. Check internet connection
2. Verify Binance API is accessible: `https://api.binance.com/api/v3/exchangeInfo`
3. Refresh browser page

### Chart Not Displaying
1. Ensure JavaScript is enabled
2. Check browser console for errors
3. Try a different browser

### Signal Not Updating
1. Click the **Refresh** button to force update
2. Wait for new candlestick to close (1 minute)
3. Try selecting a different pair, then re-selecting

---

## 📁 Project Structure

```
Price action binance live/
├── app.py                 # Main Flask application
├── config.py              # Configuration settings
├── analysis.py            # Technical analysis engine
├── binance_client.py      # Binance API client
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Frontend HTML
└── static/
    ├── style.css          # Dark theme styling
    └── script.js          # Frontend JavaScript logic
```

---

## 🔐 Security Notes

- This app uses **only public Binance API data** - no API keys required
- No data is stored on servers - all calculations are local
- Pair selection is validated against Binance API
- Safe for local development and production (with appropriate hosting)

---

## 🐛 Known Limitations

1. **Analysis is short-term** - Based on 1-minute candles
2. **No position management** - Signals only, no order execution
3. **Meme coins are volatile** - Signals work better in trending markets
4. **Data latency** - ~1-5 second delay from real market price
5. **No risk management** - You decide position sizing and stops

---

## 🔄 Updates & Improvements

Potential enhancements:
- [ ] Multi-timeframe analysis (5m, 15m, 1h)
- [ ] Historical backtest results
- [ ] Email/SMS alerts for signals
- [ ] Historical signal accuracy tracking
- [ ] Advanced moving averages (Bollinger Bands, etc.)
- [ ] Integration with trading APIs (execute orders)
- [ ] Machine learning signal validation
- [ ] Market open/close alerts

---

## 📞 Support & Feedback

Issues or suggestions:
1. Check troubleshooting section above
2. Review browser console logs (F12)
3. Ensure all Python packages installed correctly
4. Try running in a different browser

---

## 📜 License

This project is provided as-is for educational purposes. Use at your own risk.

---

## ⚠️ Important Disclaimer

**This application is for educational purposes only. It is NOT financial advice.**

- Past performance does not guarantee future results
- Cryptocurrency markets are highly volatile
- Always do your own research (DYOR)
- Only invest money you can afford to lose
- Consider consulting a financial advisor
- Use small position sizes while learning
- Always use stop losses

**Your investment decisions are your responsibility.**

---

## 🌟 Happy Trading!

May your meme coins to the moon! 🚀

**Disclaimer:** *This is a tool for analysis and education. Cryptocurrencies are speculative and risky. Trade responsibly.*
