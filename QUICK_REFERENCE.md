# Quick Reference Guide - Binance Meme Coin Tracker

## 🚀 Getting Started (5 Minutes)

### macOS/Linux
```bash
# 1. Navigate to project folder
cd "Price action binance live"

# 2. Run setup script
bash setup.sh

# 3. The app will start automatically
# Open: http://localhost:5000
```

### Windows
```cmd
# 1. Navigate to project folder
cd "Price action binance live"

# 2. Run setup script
setup.bat

# 3. Choose to start app when prompted
```

### Manual Setup
```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate it
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run tests (optional)
python test_analysis.py

# 5. Start the app
python app.py

# 6. Open browser
# http://localhost:5000
```

---

## 🎯 Common Tasks

### Change Technical Indicators

**File:** `config.py`

```python
# Make candles more sensitive to RSI signals
RSI_OVERBOUGHT = 60    # was 70
RSI_OVERSOLD = 40      # was 30

# Track faster trends
EMA_SHORT = 5          # was 9
EMA_LONG = 13          # was 21

# Detect smaller volume spikes
VOLUME_SPIKE_THRESHOLD = 1.2  # was 1.5
```

### Add a New Default Pair

**File:** `config.py`

```python
DEFAULT_PAIRS = [
    'DOGEUSDT', 
    'PEPEUSD', 
    'SHIBUSD', 
    'ETHUSDT', 
    'BTCUSDT',
    'YOURNEWPAIR'  # Add here
]
```

### Add a New Indicator

**File:** `analysis.py`

```python
def calculate_bollinger_bands(self, period=20, std_dev=2):
    """Calculate Bollinger Bands"""
    if self.df is None or len(self.df) < period:
        return None
    
    sma = self.df['close'].rolling(window=period).mean()
    std = self.df['close'].rolling(window=period).std()
    
    upper = sma + (std * std_dev)
    lower = sma - (std * std_dev)
    
    return {
        'upper': upper.iloc[-1],
        'middle': sma.iloc[-1],
        'lower': lower.iloc[-1]
    }
```

### Change Chart Update Frequency

**File:** `static/script.js`

```javascript
// Default: Updates when new candle closes (~1 minute)
// To update more frequently, modify:

function addChartData(data) {
    // Chart updates automatically with each price_update event
    // Currently adds 1 data point per WebSocket message
}

// Or modify in app.py websocket_worker():
# Only emit closed candles
if kline.get('x'):  # Change this condition
    socketio.emit('price_update', {...})
```

### Customize UI Colors

**File:** `static/style.css`

```css
:root {
    --primary-color: #1e1e2e;      /* Main background */
    --accent-color: #f0ad4e;       /* Buttons & accents */
    --bull-color: #26a65b;         /* BUY signal */
    --bear-color: #e74c3c;         /* SELL signal */
    --text-primary: #e0e0e0;       /* Main text */
    --text-secondary: #a0a0a0;     /* Dimmed text */
}
```

### Add Email Alerts

**File:** `app.py`

```python
import smtplib
from email.mime.text import MIMEText

def send_alert(symbol, signal):
    """Send signal alert via email"""
    msg = MIMEText(f"Signal: {signal['signal']}")
    msg['Subject'] = f"Alert: {symbol} - {signal['signal']}"
    
    # Configure your email SMTP settings
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login('your@email.com', 'password')
        server.send_message(msg)
```

### Record Signal History

**File:** `app.py` (add to fetch_initial_data)

```python
import json
from datetime import datetime

def log_signal(symbol, signal_data):
    """Log signal to file for backtesting"""
    with open('signals.jsonl', 'a') as f:
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'signal': signal_data
        }
        f.write(json.dumps(log_entry) + '\n')

# Call after generating signal
log_signal(symbol, signal_data)
```

---

## 🔧 Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'flask'"

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: "Address already in use" on port 5000

**Solution:**
```bash
# Change port in app.py
socketio.run(app, host='0.0.0.0', port=5001)  # Use 5001 instead

# Or kill process using port 5000
lsof -ti:5000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :5000   # Windows (find PID, then taskkill)
```

### Problem: No live price updates

**Solution:**
1. Check internet connection
2. Verify symbol is valid (try BTCUSDT)
3. Check browser console (F12) for errors
4. App automatically falls back to polling
5. Restart app: press Ctrl+C, then `python app.py`

### Problem: Wrong signals

**Solution:**
1. Check indicator settings in `config.py`
2. Verify with manual calculation
3. Run `python test_analysis.py` to test analysis module
4. Check candle data quality (minimum 30+ candles needed)

### Problem: Browser won't connect to http://localhost:5000

**Solution:**
```bash
# Verify server is running (should see):
# * Running on http://0.0.0.0:5000

# Try direct IP address:
http://127.0.0.1:5000

# Check firewall settings
# Allow Python through firewall
```

---

## 📊 Understanding Signals

### BUY Signal Meaning
"Price likely to go UP in next few minutes"
- Use for: Opening long positions, scaling in
- Risk: False breakouts, whipsaws
- Confidence: 0-100% (higher is better)

### SELL Signal Meaning
"Price likely to go DOWN in next few minutes"
- Use for: Opening short positions, taking profits
- Risk: False breakdowns, reversals
- Confidence: 0-100% (higher is better)

### HOLD Signal Meaning
"Direction uncertain, no clear bias"
- Use for: Waiting for clearer setup, avoiding trades
- Risk: Missing moves, opportunity cost
- Confidence: Always 0% (no conviction)

### Reading the Reasoning
```
RSI 28.5 - Oversold (< 30) | 
MACD positive - Upward momentum | 
Price above EMA(9) above EMA(21) - Uptrend | 
✓ BUY signal - Short-term upside likely (67% confidence)
```

What this means:
- ✓ = Bullish signal contributing to BUY
- 67% = 2 out of 3 indicators aligned (2/3 = 67%)
- Upside likely = Most indicators pointing up

---

## 📈 Strategy Examples

### Scalping (1-5 minutes)
```python
# config.py - Fast settings
CANDLE_INTERVAL = '1m'
EMA_SHORT = 5
EMA_LONG = 13
RSI_OVERBOUGHT = 65
RSI_OVERSOLD = 35
```

### Day Trading (15min - 1hr moves)
```python
# Use default config (already optimized)
# Or modify for your style:
CANDLE_INTERVAL = '1m'
EMA_SHORT = 9
EMA_LONG = 21
MACD_FAST = 12
MACD_SLOW = 26
```

### Swing Trading (Hours to days)
```python
# Longer periods, less noise
EMA_SHORT = 20
EMA_LONG = 50
VOLUME_SPIKE_THRESHOLD = 2.0
# Ignore 1-minute candles, use 5m or 15m
```

### Breakout Trading
```python
# Focus on support/resistance breaks
# Lower volume threshold for confirmation
VOLUME_SPIKE_THRESHOLD = 1.2
# Keep other indicators as default
```

---

## 🎓 Learning Resources

### Understanding Indicators
1. **RSI:** investopedia.com/terms/r/rsi.asp
2. **MACD:** investopedia.com/terms/m/macd.asp
3. **EMA:** investopedia.com/terms/e/ema.asp
4. **Volume:** investopedia.com/terms/v/volume.asp

### Technical Analysis
- "Technical Analysis from A to Z" - Steven Piotroski
- TradingView Charts - Practice live
- Investopedia Academy - Free courses

### Binance & Crypto
- Binance Academy: academy.binance.com
- CoinGecko: coingecko.com (price history)
- Bookmap: Real-time volume profile

---

## ⚙️ Advanced Configuration

### For Highly Volatile Coins
```python
# config.py
RSI_OVERBOUGHT = 60
RSI_OVERSOLD = 40
VOLUME_SPIKE_THRESHOLD = 1.2
EMA_SHORT = 5
EMA_LONG = 13
```

### For Stable Coins
```python
# config.py
RSI_OVERBOUGHT = 75
RSI_OVERSOLD = 25
VOLUME_SPIKE_THRESHOLD = 2.0
EMA_SHORT = 21
EMA_LONG = 50
```

### For Trending Markets
```python
# config.py - Follow the trend
MACD_FAST = 10      # Faster MACD
MACD_SLOW = 20
MACD_SIGNAL = 7
EMA_SHORT = 7
EMA_LONG = 21
```

### For Range/Sideways Markets
```python
# config.py - Catch extremes
RSI_OVERBOUGHT = 80
RSI_OVERSOLD = 20
VOLUME_SPIKE_THRESHOLD = 2.0
EMA_SHORT = 5
EMA_LONG = 13
```

---

## 🔐 Security Checklist

- [ ] Changed `SECRET_KEY` in `config.py` (production)
- [ ] Set `DEBUG = False` (production)
- [ ] Firewall allows only needed ports
- [ ] No sensitive data in logs
- [ ] API key not stored anywhere (using public data only)
- [ ] HTTPS enabled (if deployed online)
- [ ] Regular backups of signal history
- [ ] Monitor resource usage (CPU, memory)

---

## 📱 Mobile Access

To access from other devices on your network:

1. Find your computer's IP address:
```bash
# macOS/Linux
ifconfig | grep inet

# Windows
ipconfig | findstr /I "IPv4"
```

2. Access from phone/tablet:
```
http://YOUR_IP:5000
```

Example: `http://192.168.1.100:5000`

---

## 🚀 Deployment Checklist

Before going live:
- [ ] Test all trading pairs
- [ ] Verify WebSocket connectivity
- [ ] Check database (if using)
- [ ] Set production config
- [ ] Enable logging
- [ ] Setup monitoring
- [ ] Backup important data
- [ ] Document custom modifications
- [ ] Create recovery plan
- [ ] Test error recovery

---

## 📞 Quick Help

### Reset Everything
```bash
# Start fresh
rm -rf venv __pycache__
bash setup.sh  # or setup.bat on Windows
```

### Start Fresh with Clean Data
```bash
# App doesn't persist data by default
# Just restart:
python app.py
```

### Check Version
```bash
python --version
pip list | grep flask
pip list | grep socketio
```

### Run Tests
```bash
python test_analysis.py
```

### View Logs
```bash
# Terminal output shows logs while running
# For file logging, check logs/ directory
```

---

## 💡 Pro Tips

1. **Combine multiple signals** - Don't rely solely on one pair
2. **Backtest manually** - Paper trade first to learn
3. **Keep position size small** - Learn before risking big
4. **Monitor market conditions** - Signals work better in trends
5. **Track performance** - Save signals, measure accuracy
6. **Adjust parameters** - Optimize for your timeframe
7. **Use stop losses** - Always have an exit plan
8. **Review reasoning** - Understand WHY not just WHAT

---

## 🎯 Next Steps

1. **Run the app** - Get it working first
2. **Select a pair** - Start with BTCUSDT
3. **Observe patterns** - Watch for 5-10 minutes
4. **Paper trade** - Not real money
5. **Read reasoning** - Understand the logic
6. **Adjust settings** - Customize for your style
7. **Backtest** - Test your strategy historically
8. **Go live** - Start small, scale gradually

---

## 📝 Cheat Sheet

```bash
# Setup
bash setup.sh                      # Auto setup (macOS/Linux)
setup.bat                          # Auto setup (Windows)

# Running
python app.py                      # Start app
python test_analysis.py            # Run tests

# Configuration
config.py                          # Change indicators
static/style.css                   # Change colors
analysis.py                        # Add new indicators

# Troubleshooting
pip install -r requirements.txt    # Reinstall packages
source venv/bin/activate           # Activate venv (macOS/Linux)
venv\Scripts\activate              # Activate venv (Windows)
Ctrl+C                            # Stop app
```

---

**Remember: Always start small, learn first, then scale!** 🚀

For detailed information, see:
- `README.md` - Overview & setup
- `API_DOCS.md` - Technical API reference
- `DEVELOPMENT.md` - Architecture & development
- `config.py` - All configurable parameters
