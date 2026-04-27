"""Main Flask application for Binance price tracking and analysis."""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit, join_room, leave_room
import json
import threading
import time
from datetime import datetime
import requests
from websocket import create_connection
import logging

from config import (
    DEBUG, SECRET_KEY, BINANCE_WS_BASE, CANDLE_INTERVAL,
    CANDLE_LIMIT, WS_RECONNECT_INTERVAL, DEFAULT_PAIRS
)
from binance_client import BinanceClient
from analysis import TechnicalAnalyzer

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom JSON encoder for numpy and bool types
class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        import numpy as np
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, bool):
            return str(obj)
        return super().default(obj)

# Initialize Flask app
app = Flask(__name__)
app.json_encoder = CustomJSONEncoder
app.config['SECRET_KEY'] = SECRET_KEY
app.config['DEBUG'] = DEBUG
socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode='threading',
    ping_timeout=10,
    ping_interval=5
)

# Global variables
binance_client = BinanceClient()
analyzer = TechnicalAnalyzer()
active_connections = {}  # Track WebSocket connections per symbol
update_threads = {}  # Track update threads
current_symbol = None
ws_data = {}  # Store latest WebSocket data


@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/api/pairs')
def get_pairs():
    """Get available trading pairs."""
    try:
        # Fetch all available pairs
        all_pairs = binance_client.get_available_pairs()
        
        # Return popular pairs first
        popular = [p for p in all_pairs if any(
            coin in p['symbol'] for coin in ['DOGE', 'PEPE', 'SHIB', 'ETH', 'BTC']
        )]
        
        return jsonify({
            'success': True,
            'pairs': popular + [p for p in all_pairs if p not in popular]
        })
    except Exception as e:
        logger.error(f"Error fetching pairs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/validate/<symbol>')
def validate_symbol(symbol):
    """Validate if a symbol exists on Binance."""
    is_valid = binance_client.validate_symbol(symbol)
    return jsonify({'valid': is_valid})


@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    logger.info(f"Client connected: {request.sid}")
    emit('connection_response', {'status': 'connected'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    logger.info(f"Client disconnected: {request.sid}")
    # Stop WebSocket if this was the last connection
    if len(active_connections) == 0:
        stop_all_websockets()


@socketio.on('select_pair')
def handle_select_pair(data):
    """Handle pair selection from client."""
    global current_symbol
    
    symbol = data.get('symbol', '').upper()
    
    if not symbol:
        emit('error', {'message': 'Symbol not provided'})
        return
    
    # Validate symbol
    if not binance_client.validate_symbol(symbol):
        emit('error', {'message': f'Invalid symbol: {symbol}'})
        return
    
    current_symbol = symbol
    logger.info(f"Symbol selected: {symbol}")
    
    # Start WebSocket for this symbol
    start_websocket(symbol)
    
    # Fetch initial candles
    fetch_initial_data(symbol)
    
    # Emit confirmation
    emit('pair_selected', {
        'symbol': symbol,
        'status': 'Fetching live data...'
    })


def start_websocket(symbol):
    """Start WebSocket connection for a symbol."""
    if symbol in active_connections:
        logger.info(f"WebSocket already active for {symbol}")
        return
    
    # Start WebSocket in background thread
    ws_thread = threading.Thread(
        target=websocket_worker,
        args=(symbol,),
        daemon=True
    )
    update_threads[symbol] = ws_thread
    ws_thread.start()
    logger.info(f"WebSocket thread started for {symbol}")


def websocket_worker(symbol):
    """
    WebSocket worker thread to fetch live price updates.
    Falls back to REST polling if WebSocket fails.
    """
    stream_name = f"{symbol.lower()}@kline_1m"
    ws_url = f"{BINANCE_WS_BASE}/{stream_name}"
    
    retry_count = 0
    max_retries = 5
    
    while symbol in active_connections or retry_count < max_retries:
        try:
            logger.info(f"Connecting WebSocket for {symbol}...")
            ws = create_connection(ws_url, timeout=10)
            active_connections[symbol] = True
            retry_count = 0
            
            while symbol in active_connections:
                try:
                    # Receive message with timeout
                    msg = ws.recv()
                    if msg:
                        data = json.loads(msg)
                        kline = data.get('k', {})
                        
                        # Only process closed candles
                        if kline.get('x'):  # 'x' is True when candle is closed
                            ws_data[symbol] = {
                                'time': kline.get('t'),
                                'open': float(kline.get('o', 0)),
                                'high': float(kline.get('h', 0)),
                                'low': float(kline.get('l', 0)),
                                'close': float(kline.get('c', 0)),
                                'volume': float(kline.get('v', 0)),
                                'timestamp': datetime.now().isoformat()
                            }
                            
                            # Emit price update to all connected clients
                            socketio.emit('price_update', {
                                'symbol': symbol,
                                'price': ws_data[symbol]['close'],
                                'high': ws_data[symbol]['high'],
                                'low': ws_data[symbol]['low'],
                                'volume': ws_data[symbol]['volume'],
                                'timestamp': ws_data[symbol]['timestamp']
                            })
                except json.JSONDecodeError:
                    pass
                except Exception as e:
                    logger.warning(f"Error in WebSocket loop for {symbol}: {e}")
                    break
            
            ws.close()
        except Exception as e:
            logger.error(f"WebSocket error for {symbol}: {e}")
            retry_count += 1
            
            if retry_count < max_retries:
                time.sleep(WS_RECONNECT_INTERVAL)
            else:
                logger.warning(f"Max retries reached for {symbol}, switching to polling")
                # Fall back to REST polling
                polling_worker(symbol)
        finally:
            active_connections.pop(symbol, None)


def polling_worker(symbol):
    """
    REST API polling fallback when WebSocket is unavailable.
    """
    last_candle_time = 0
    
    while symbol in active_connections:
        try:
            # Fetch latest kline
            klines = binance_client.get_klines(symbol, '1m', limit=1)
            
            if klines:
                candle = klines[0]
                
                # Only emit if candle time changed
                if candle['time'] != last_candle_time:
                    last_candle_time = candle['time']
                    
                    socketio.emit('price_update', {
                        'symbol': symbol,
                        'price': candle['close'],
                        'high': candle['high'],
                        'low': candle['low'],
                        'volume': candle['volume'],
                        'timestamp': datetime.now().isoformat()
                    })
            
            time.sleep(2)  # Poll every 2 seconds
        except Exception as e:
            logger.error(f"Polling error for {symbol}: {e}")
            time.sleep(5)


def convert_to_serializable(obj):
    """Convert non-JSON-serializable objects to serializable types."""
    import numpy as np
    
    if isinstance(obj, dict):
        return {k: convert_to_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_serializable(item) for item in obj]
    # Check for numpy types first (before Python bool since bool is subclass of int)
    elif isinstance(obj, (np.bool_, bool)):
        return int(obj)
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (float, int)):
        # Check for NaN and infinity
        if isinstance(obj, float):
            if obj != obj or obj == float('inf') or obj == float('-inf'):
                return 0
        return obj
    else:
        return obj


def fetch_initial_data(symbol):
    """Fetch initial candle data and perform analysis."""
    try:
        # Fetch candles
        candles = binance_client.get_klines(symbol, CANDLE_INTERVAL, CANDLE_LIMIT)
        
        if not candles:
            emit('error', {'message': f'Failed to fetch candles for {symbol}'})
            return
        
        # Load into analyzer
        analyzer.load_candles(candles)
        
        # Generate signal
        signal_data = analyzer.generate_signal()
        price_stats = analyzer.get_price_stats()
        
        # Convert to JSON-serializable format
        signal_data = convert_to_serializable(signal_data)
        price_stats = convert_to_serializable(price_stats)
        candles = convert_to_serializable(candles[-20:])
        
        # Emit data to clients
        socketio.emit('data_loaded', {
            'symbol': symbol,
            'signal': signal_data,
            'stats': price_stats,
            'candles': candles,
            'timestamp': datetime.now().isoformat()
        })
        
        logger.info(f"Initial data loaded for {symbol}: {signal_data['signal']}")
        
        # Start active connection flag
        active_connections[symbol] = True
        
    except Exception as e:
        logger.error(f"Error fetching initial data for {symbol}: {e}")
        emit('error', {'message': str(e)})


@socketio.on('update_analysis')
def handle_update_analysis():
    """Recalculate and send analysis on demand."""
    global current_symbol
    
    if not current_symbol:
        emit('error', {'message': 'No symbol selected'})
        return
    
    try:
        # Fetch fresh candles
        candles = binance_client.get_klines(current_symbol, CANDLE_INTERVAL, CANDLE_LIMIT)
        
        if candles:
            analyzer.load_candles(candles)
            signal_data = analyzer.generate_signal()
            price_stats = analyzer.get_price_stats()
            
            # Convert to JSON-serializable format
            signal_data = convert_to_serializable(signal_data)
            price_stats = convert_to_serializable(price_stats)
            
            socketio.emit('analysis_updated', {
                'symbol': current_symbol,
                'signal': signal_data,
                'stats': price_stats,
                'timestamp': datetime.now().isoformat()
            })
    except Exception as e:
        logger.error(f"Error updating analysis: {e}")
        emit('error', {'message': str(e)})


@socketio.on('stop_tracking')
def handle_stop_tracking():
    """Stop tracking the current symbol."""
    global current_symbol
    
    if current_symbol:
        active_connections.pop(current_symbol, None)
        current_symbol = None
        emit('tracking_stopped', {'status': 'success'})
        logger.info("Tracking stopped")


def stop_all_websockets():
    """Stop all active WebSocket connections."""
    active_connections.clear()
    logger.info("All WebSocket connections stopped")


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal error: {error}")
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    logger.info("Starting Flask app...")
    socketio.run(
        app,
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
