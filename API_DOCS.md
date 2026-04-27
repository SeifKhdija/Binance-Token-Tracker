# API Documentation - Binance Meme Coin Tracker

## WebSocket Events (Client ↔ Server)

### Client to Server Events

#### `select_pair`
Select a trading pair to track.

```javascript
socket.emit('select_pair', {
    symbol: 'DOGEUSDT'  // Binance symbol format
});
```

Response: `pair_selected` or `error`

#### `update_analysis`
Force recalculation of technical analysis for current symbol.

```javascript
socket.emit('update_analysis');
```

Response: `analysis_updated` or `error`

#### `stop_tracking`
Stop tracking the current symbol.

```javascript
socket.emit('stop_tracking');
```

Response: `tracking_stopped`

---

### Server to Client Events

#### `connection_response`
Confirmation of successful connection.

```javascript
{
    status: 'connected'
}
```

#### `pair_selected`
Confirmation when a pair is selected and data loading begins.

```javascript
{
    symbol: 'DOGEUSDT',
    status: 'Fetching live data...'
}
```

#### `data_loaded`
Initial analysis data for the selected pair.

```javascript
{
    symbol: 'DOGEUSDT',
    signal: {
        signal: 'BUY',                    // 'BUY', 'SELL', or 'HOLD'
        confidence: 0.75,                 // 0.0 - 1.0
        reasoning: '...',                 // Detailed explanation
        indicators: {
            rsi: 28.5,
            macd_line: 0.00045,
            signal_line: 0.00038,
            macd_histogram: 0.00007,
            ema_short: 0.5234,
            ema_long: 0.5198,
            trend: 'bullish',
            volume_spike: true,
            volume_spike_ratio: 1.82,
            breakout_detected: false,
            breakout_type: 'none',
            current_price: 0.5245
        }
    },
    stats: {
        current_price: 0.5245,
        high_24h: 0.5298,
        low_24h: 0.5102,
        avg_price: 0.5175,
        price_change: 0.0143,
        price_change_percent: 2.81
    },
    candles: [
        {
            time: 1681234560000,
            open: 0.5120,
            high: 0.5250,
            low: 0.5115,
            close: 0.5240,
            volume: 2500000,
            quote_asset_volume: 1312500
        },
        // ... more candles
    ],
    timestamp: '2024-04-16T10:30:45.123Z'
}
```

#### `price_update`
Live price update when a new candle closes.

```javascript
{
    symbol: 'DOGEUSDT',
    price: 0.5250,
    high: 0.5265,
    low: 0.5210,
    volume: 2850000,
    timestamp: '2024-04-16T10:31:45.123Z'
}
```

#### `analysis_updated`
Updated analysis after manual refresh or significant changes.

```javascript
{
    symbol: 'DOGEUSDT',
    signal: { /* same as data_loaded */ },
    stats: { /* same as data_loaded */ },
    timestamp: '2024-04-16T10:31:45.123Z'
}
```

#### `error`
Error message from server.

```javascript
{
    message: 'Invalid symbol: DOGE'
}
```

#### `tracking_stopped`
Confirmation that tracking has stopped.

```javascript
{
    status: 'success'
}
```

---

## REST API Endpoints

### GET `/api/pairs`
Fetch all available trading pairs.

**Response:**
```json
{
    "success": true,
    "pairs": [
        {
            "symbol": "DOGEUSDT",
            "base": "DOGE",
            "quote": "USDT"
        },
        // ... more pairs
    ]
}
```

### GET `/api/validate/<symbol>`
Validate if a symbol exists.

**Example:** `/api/validate/DOGEUSDT`

**Response:**
```json
{
    "valid": true
}
```

---

## Technical Indicators Reference

### RSI (Relative Strength Index)
- **Period:** 14 candles
- **Range:** 0-100
- **Interpretation:**
  - `> 70`: Overbought (potential sell signal)
  - `< 30`: Oversold (potential buy signal)
  - `30-70`: Neutral zone

### MACD (Moving Average Convergence Divergence)
- **Fast EMA:** 12 periods
- **Slow EMA:** 26 periods
- **Signal Line:** 9-period EMA of MACD
- **Histogram:** MACD - Signal Line
- **Interpretation:**
  - MACD > Signal Line & Histogram > 0: Bullish
  - MACD < Signal Line & Histogram < 0: Bearish

### EMA (Exponential Moving Average)
- **Short:** 9 periods (recent trend)
- **Long:** 21 periods (longer trend)
- **Interpretation:**
  - Price > EMA(9) > EMA(21): Strong uptrend
  - Price < EMA(9) < EMA(21): Strong downtrend
  - Mixed: Consolidation Phase

### Volume Analysis
- **Threshold:** 1.5x average volume = spike detected
- **Interpretation:**
  - High volume + uptrend: Bullish confirmation
  - High volume + downtrend: Bearish confirmation
  - Low volume: Weak move

### Trend Detection
- **Bullish:** Price above both EMAs
- **Bearish:** Price below both EMAs
- **Sideways:** Mixed condition

### Breakout Detection
- **Upside Breakout:** Price breaks above 20-period high
- **Downside Breakout:** Price breaks below 20-period low

---

## Signal Generation Logic

### BUY Signal
Generated when bullish indicators align:
- RSI < 30 (oversold)
- MACD above signal line
- Price above both EMAs
- Volume spike (optional)
- Breakout above resistance (optional)

**Confidence:** (# of bullish signals) / (total signals)

### SELL Signal
Generated when bearish indicators align:
- RSI > 70 (overbought)
- MACD below signal line
- Price below both EMAs
- Volume spike with downtrend (optional)
- Breakout below support (optional)

**Confidence:** (# of bearish signals) / (total signals)

### HOLD Signal
Generated when:
- Signals are mixed (bullish vs bearish indicators conflict)
- No clear-cut indicators align
- Market is in consolidation phase

**Confidence:** 0% (no clear direction)

---

## Data Format Examples

### Candle Data Structure
```python
{
    'time': 1681234560000,              # Unix timestamp in milliseconds
    'open': 0.5120,                     # Opening price
    'high': 0.5250,                     # Highest price in period
    'low': 0.5115,                      # Lowest price in period
    'close': 0.5240,                    # Closing price
    'volume': 2500000,                  # Volume in base asset
    'quote_asset_volume': 1312500       # Volume in quote asset (USDT)
}
```

### Signal Data Structure
```python
{
    'signal': 'BUY',                    # Trading signal
    'confidence': 0.75,                 # Confidence level (0.0-1.0)
    'reasoning': 'Signal text...',      # Detailed reasoning
    'indicators': {
        'rsi': 28.5,
        'macd_line': 0.00045,
        'signal_line': 0.00038,
        'macd_histogram': 0.00007,
        'ema_short': 0.5234,
        'ema_long': 0.5198,
        'trend': 'bullish',
        'volume_spike': True,
        'volume_spike_ratio': 1.82,
        'breakout_detected': False,
        'breakout_type': 'none',
        'current_price': 0.5245
    }
}
```

---

## Error Handling

### Common Errors

#### Invalid Symbol
```json
{
    "message": "Invalid symbol: INVALIDUSDT"
}
```

**Solution:** Use valid Binance trading pair format (e.g., DOGEUSDT)

#### Connection Timeout
```json
{
    "message": "Connection timeout"
}
```

**Solution:** Check internet connection, app will automatically retry

#### Insufficient Data
```json
{
    "message": "Insufficient data for analysis"
}
```

**Solution:** Wait for more candles to load (app needs ~30+ candles)

---

## Rate Limiting

- Binance API: 1200 requests per minute (handled internally)
- WebSocket: Unlimited (separate connection)
- Client can make requests as frequently as needed
- App handles rate limiting transparently

---

## Browser Compatibility

### Tested & Supported
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+
- Opera 76+

### Required Features
- WebSocket support
- ES6 JavaScript
- CSS Grid & Flexbox
- LocalStorage

---

## Performance Considerations

### Data Points
- **Candles stored:** Last 100 candles (≈100 minutes)
- **Chart display:** Last 20 candles (≈20 minutes)
- **Memory usage:** ~5-10 MB typically
- **Network:** ~10 KB per price update

### Optimization Tips
1. **Refresh rate:** New candle every 1 minute
2. **Chart updates:** Optimized with Chart.js
3. **WebSocket:** Binary protocol for minimal bandwidth
4. **Compression:** Automatic gzip compression

---

## Deployment

### Production Requirements
- Python 3.8+
- 512MB RAM minimum
- 100MB disk space
- Stable internet connection
- Port 5000 available (or configure)

### Production Configuration
Edit `config.py`:
```python
DEBUG = False
FLASK_ENV = 'production'
```

### Production Server
Use Gunicorn (included in requirements):
```bash
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app
```

---

## Troubleshooting

### WebSocket Connection Issues
1. Check firewall settings
2. Ensure internet connection
3. Check browser console (F12) for errors
4. Try different browser

### No Live Updates
1. App falls back to REST polling
2. Check if pair is still valid on Binance
3. Try selecting different pair
4. Restart application

### Incorrect Signals
1. Check if timeframe (1 minute) fits your trading style
2. Verify indicator parameters in `config.py`
3. Analyze reasoning text for indicator details
4. Consider market conditions (trending vs ranging)

---

## Advanced Usage

### Custom Analysis
Modify `analysis.py` to add custom indicators:

```python
def calculate_custom_indicator(self):
    """Your custom indicator"""
    if self.df is None:
        return None
    # Your calculation
    return result
```

### Webhook Integration
Send signals to external systems:

```python
# In app.py
import requests

def send_webhook(signal_data):
    requests.post('https://your-webhook.url', json=signal_data)
```

### Database Integration
Store historical signals for backtesting:

```python
# Modify analysis.py to log signals to database
import sqlite3

def log_signal(symbol, signal_data):
    # Save to database
    pass
```

---

## Support & Resources

- **GitHub:** [Repository URL]
- **Documentation:** See README.md
- **Issues:** Report bugs with screenshots and logs
- **Binance API:** https://binance-docs.github.io/apidocs/

---

## Version History

### v1.0.0
- Initial release
- WebSocket support
- 5 technical indicators
- Dark UI theme
- Real-time analysis
