"""Binance API client for fetching market data."""

import requests
import time
from datetime import datetime
from config import BINANCE_API_BASE, CANDLE_INTERVAL, CANDLE_LIMIT
from binance.client import Client
from binance.exceptions import BinanceAPIException
import json


class BinanceClient:
    """Client for Binance API - no authentication required for public data."""

    def __init__(self):
        self.base_url = BINANCE_API_BASE
        self.session = requests.Session()

    def get_available_pairs(self):
        """Fetch all available trading pairs from Binance (spot + futures)."""
        # Fallback list of popular pairs (in case API is unavailable)
        fallback_pairs = [
            {'symbol': 'BTCUSDT', 'base': 'BTC', 'quote': 'USDT'},
            {'symbol': 'ETHUSDT', 'base': 'ETH', 'quote': 'USDT'},
            {'symbol': 'DOGEUSDT', 'base': 'DOGE', 'quote': 'USDT'},
            {'symbol': 'PEPEUSD', 'base': 'PEPE', 'quote': 'USD'},
            {'symbol': 'SHIBUSD', 'base': 'SHIB', 'quote': 'USD'},
            {'symbol': 'BNBUSDT', 'base': 'BNB', 'quote': 'USDT'},
            {'symbol': 'XRPUSDT', 'base': 'XRP', 'quote': 'USDT'},
            {'symbol': 'ADAUSDT', 'base': 'ADA', 'quote': 'USDT'},
            {'symbol': 'SOLUSDT', 'base': 'SOL', 'quote': 'USDT'},
            {'symbol': 'DOGEUSD', 'base': 'DOGE', 'quote': 'USD'},
            {'symbol': 'LTCUSDT', 'base': 'LTC', 'quote': 'USDT'},
            {'symbol': 'AVAXUSDT', 'base': 'AVAX', 'quote': 'USDT'},
        ]
        
        all_symbols = set()  # Use set to avoid duplicates
        
        try:
            # Fetch SPOT pairs
            url = f"{self.base_url}/exchangeInfo"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            symbols_list = []
            
            # Get ALL trading pairs from spot market
            for symbol in data['symbols']:
                if symbol['status'] == 'TRADING':
                    symbol_name = symbol['symbol']
                    if symbol['quoteAsset'] in ['USDT', 'BUSD', 'USDC', 'USD']:
                        pair = {
                            'symbol': symbol_name,
                            'base': symbol['baseAsset'],
                            'quote': symbol['quoteAsset']
                        }
                        symbols_list.append(pair)
                        all_symbols.add(symbol_name)
        except Exception as e:
            print(f"Error fetching spot pairs: {e}")
        
        try:
            # Fetch USD-M FUTURES pairs (perpetual)
            futures_url = 'https://fapi.binance.com/fapi/v1/exchangeInfo'
            response = self.session.get(futures_url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Get ALL futures pairs
            for symbol in data['symbols']:
                if symbol['status'] == 'TRADING' and symbol.get('contractType') == 'PERPETUAL':
                    symbol_name = symbol['symbol']
                    # Only add if not already in spot market (avoid duplicates)
                    if symbol_name not in all_symbols:
                        pair = {
                            'symbol': symbol_name,
                            'base': symbol['baseAsset'],
                            'quote': symbol['quoteAsset']
                        }
                        symbols_list.append(pair)
                        all_symbols.add(symbol_name)
        except Exception as e:
            print(f"Error fetching futures pairs: {e}")
        
        # Return sorted list with 500+ pairs from both spot and futures
        return sorted(symbols_list, key=lambda x: x['symbol']) if symbols_list else fallback_pairs

    def get_current_price(self, symbol):
        """Get current price for a symbol."""
        try:
            url = f"{self.base_url}/ticker/price"
            params = {'symbol': symbol}
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return {
                'symbol': data['symbol'],
                'price': float(data['price']),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error fetching price for {symbol}: {e}")
            return None

    def get_klines(self, symbol, interval=CANDLE_INTERVAL, limit=CANDLE_LIMIT):
        """
        Fetch candlestick data (klines) from Binance.
        
        Returns list of candles with format:
        {
            'time': timestamp (ms),
            'open': open price,
            'high': high price,
            'low': low price,
            'close': close price,
            'volume': base asset volume,
            'quote_asset_volume': quote asset volume
        }
        """
        try:
            url = f"{self.base_url}/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            raw_klines = response.json()
            candles = []
            
            for kline in raw_klines:
                candle = {
                    'time': kline[0],
                    'open': float(kline[1]),
                    'high': float(kline[2]),
                    'low': float(kline[3]),
                    'close': float(kline[4]),
                    'volume': float(kline[5]),
                    'quote_asset_volume': float(kline[7])
                }
                candles.append(candle)
            
            return candles
        except Exception as e:
            print(f"Error fetching klines for {symbol}: {e}")
            return []

    def get_24h_ticker(self, symbol):
        """Get 24h ticker data for a symbol."""
        try:
            url = f"{self.base_url}/ticker/24hr"
            params = {'symbol': symbol}
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            return {
                'symbol': data['symbol'],
                'price_change': float(data['priceChange']),
                'price_change_percent': float(data['priceChangePercent']),
                'high_price': float(data['highPrice']),
                'low_price': float(data['lowPrice']),
                'volume': float(data['volume']),
                'quote_asset_volume': float(data['quoteAssetVolume'])
            }
        except Exception as e:
            print(f"Error fetching 24h ticker for {symbol}: {e}")
            return None

    def validate_symbol(self, symbol):
        """Check if a symbol is valid on Binance."""
        if not symbol or not isinstance(symbol, str):
            return False
        
        # Known valid pairs (always accept these)
        known_valid = {
            'BTCUSDT', 'ETHUSDT', 'DOGEUSDT', 'PEPEUSD', 'SHIBUSD',
            'BNBUSDT', 'XRPUSDT', 'ADAUSDT', 'SOLUSDT', 'DOGEUSD',
            'LTCUSDT', 'AVAXUSDT'
        }
        
        if symbol in known_valid:
            return True
        
        try:
            url = f"{self.base_url}/ticker/24hr"
            params = {'symbol': symbol}
            response = self.session.get(url, params=params, timeout=5)
            return response.status_code == 200
        except:
            # If API fails, still allow symbol if it looks reasonable (ends in USDT or USD)
            return symbol.endswith('USDT') or symbol.endswith('USD')

    def format_symbol(self, base, quote):
        """Format base and quote to proper Binance symbol format."""
        return f"{base.upper()}{quote.upper()}"
