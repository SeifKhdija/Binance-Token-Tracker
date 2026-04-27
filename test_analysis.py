"""
Test suite for analyzing technical indicators module
Run this to verify all analysis functions work correctly
"""

import sys
import json
from datetime import datetime, timedelta
import pandas as pd
from analysis import TechnicalAnalyzer

def generate_sample_candles(count=100, start_price=0.5, volatility=0.02):
    """Generate sample candle data for testing"""
    candles = []
    current_price = start_price
    current_time = datetime.now() - timedelta(minutes=count)
    
    for i in range(count):
        # Random walk
        change = (1 - 2 * (i % 2)) * volatility * current_price
        current_price += change
        
        open_price = current_price
        close_price = current_price + (0.5 - (i % 1)) * volatility * current_price
        high_price = max(open_price, close_price) * (1 + 0.005)
        low_price = min(open_price, close_price) * (1 - 0.005)
        volume = 1000000 + (i * 100000) % 5000000
        
        candle = {
            'time': int(current_time.timestamp() * 1000),
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume,
            'quote_asset_volume': volume * close_price
        }
        
        candles.append(candle)
        current_time += timedelta(minutes=1)
    
    return candles

def test_analyzer():
    """Test the technical analyzer"""
    print("=" * 60)
    print("🧪 Technical Analysis Module Test")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = TechnicalAnalyzer()
    
    # Generate test data
    print("\n📊 Generating sample candle data...")
    candles = generate_sample_candles(count=100, start_price=0.5, volatility=0.03)
    print(f"✅ Generated {len(candles)} candles")
    
    # Load data
    print("\n📥 Loading candles into analyzer...")
    analyzer.load_candles(candles)
    print("✅ Candles loaded")
    
    # Test RSI
    print("\n📈 Testing RSI calculation...")
    rsi = analyzer.calculate_rsi()
    print(f"   RSI (14): {rsi:.2f}")
    assert rsi is not None and 0 <= rsi <= 100, "RSI calculation failed"
    print("✅ RSI calculation OK")
    
    # Test MACD
    print("\n📊 Testing MACD calculation...")
    macd_line, signal_line, histogram = analyzer.calculate_macd()
    print(f"   MACD Line: {macd_line:.8f}")
    print(f"   Signal Line: {signal_line:.8f}")
    print(f"   Histogram: {histogram:.8f}")
    assert macd_line is not None, "MACD calculation failed"
    print("✅ MACD calculation OK")
    
    # Test EMA
    print("\n💨 Testing EMA calculations...")
    ema_short = analyzer.calculate_ema_short()
    ema_long = analyzer.calculate_ema_long()
    print(f"   EMA Short (9): {ema_short:.8f}")
    print(f"   EMA Long (21): {ema_long:.8f}")
    assert ema_short is not None and ema_long is not None, "EMA calculation failed"
    print("✅ EMA calculations OK")
    
    # Test volume spike
    print("\n💪 Testing volume spike detection...")
    is_spike, ratio = analyzer.calculate_volume_spike()
    print(f"   Volume Spike: {is_spike}")
    print(f"   Spike Ratio: {ratio:.2f}x")
    print("✅ Volume spike detection OK")
    
    # Test trend detection
    print("\n🔄 Testing trend detection...")
    trend = analyzer.calculate_trend()
    print(f"   Trend: {trend.upper()}")
    assert trend in ['bullish', 'bearish', 'sideways', 'unknown'], "Trend detection failed"
    print("✅ Trend detection OK")
    
    # Test breakout detection
    print("\n💥 Testing breakout detection...")
    breakout_detected, breakout_type = analyzer.detect_breakout()
    print(f"   Breakout Detected: {breakout_detected}")
    print(f"   Breakout Type: {breakout_type}")
    print("✅ Breakout detection OK")
    
    # Test signal generation
    print("\n🎯 Testing signal generation...")
    signal_data = analyzer.generate_signal()
    print(f"   Signal: {signal_data['signal']}")
    print(f"   Confidence: {signal_data['confidence']*100:.0f}%")
    print(f"   Reasoning: {signal_data['reasoning'][:100]}...")
    assert signal_data['signal'] in ['BUY', 'SELL', 'HOLD'], "Signal generation failed"
    print("✅ Signal generation OK")
    
    # Test price stats
    print("\n💰 Testing price statistics...")
    stats = analyzer.get_price_stats()
    print(f"   Current Price: ${stats['current_price']:.8f}")
    print(f"   High (range): ${stats['high_24h']:.8f}")
    print(f"   Low (range): ${stats['low_24h']:.8f}")
    print(f"   Change: {stats['price_change_percent']:.2f}%")
    print("✅ Price statistics OK")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)
    
    return True

def test_with_bullish_data():
    """Test analyzer with simulated bullish trend"""
    print("\n" + "=" * 60)
    print("📈 Testing Bullish Scenario")
    print("=" * 60)
    
    analyzer = TechnicalAnalyzer()
    
    # Create uptrend candles
    candles = []
    current_time = datetime.now() - timedelta(minutes=100)
    current_price = 1.0
    
    for i in range(100):
        # Consistent uptrend with small dips
        trend_factor = 0.005
        if i % 10 == 0:
            trend_factor = -0.002
        
        current_price *= (1 + trend_factor)
        
        open_price = current_price * 0.999
        close_price = current_price * 1.001
        high_price = current_price * 1.01
        low_price = current_price * 0.99
        volume = 2000000 + (i * 50000)
        
        candle = {
            'time': int(current_time.timestamp() * 1000),
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume,
            'quote_asset_volume': volume * close_price
        }
        
        candles.append(candle)
        current_time += timedelta(minutes=1)
    
    analyzer.load_candles(candles)
    signal_data = analyzer.generate_signal()
    
    print(f"Signal: {signal_data['signal']}")
    print(f"Confidence: {signal_data['confidence']*100:.0f}%")
    print(f"Reasoning: {signal_data['reasoning']}")
    
    # In bullish trend, we should get BUY or HOLD
    assert signal_data['signal'] in ['BUY', 'HOLD'], f"Expected BUY or HOLD in uptrend, got {signal_data['signal']}"
    print("✅ Bullish scenario test passed!")

def test_with_bearish_data():
    """Test analyzer with simulated bearish trend"""
    print("\n" + "=" * 60)
    print("📉 Testing Bearish Scenario")
    print("=" * 60)
    
    analyzer = TechnicalAnalyzer()
    
    # Create downtrend candles
    candles = []
    current_time = datetime.now() - timedelta(minutes=100)
    current_price = 2.0
    
    for i in range(100):
        # Consistent downtrend
        trend_factor = -0.005
        if i % 10 == 0:
            trend_factor = 0.002
        
        current_price *= (1 + trend_factor)
        
        open_price = current_price * 1.001
        close_price = current_price * 0.999
        high_price = current_price * 1.01
        low_price = current_price * 0.99
        volume = 2000000 + (i * 50000)
        
        candle = {
            'time': int(current_time.timestamp() * 1000),
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price,
            'volume': volume,
            'quote_asset_volume': volume * close_price
        }
        
        candles.append(candle)
        current_time += timedelta(minutes=1)
    
    analyzer.load_candles(candles)
    signal_data = analyzer.generate_signal()
    
    print(f"Signal: {signal_data['signal']}")
    print(f"Confidence: {signal_data['confidence']*100:.0f}%")
    print(f"Reasoning: {signal_data['reasoning']}")
    
    # In bearish trend, we should get SELL or HOLD
    assert signal_data['signal'] in ['SELL', 'HOLD'], f"Expected SELL or HOLD in downtrend, got {signal_data['signal']}"
    print("✅ Bearish scenario test passed!")

if __name__ == '__main__':
    try:
        test_analyzer()
        test_with_bullish_data()
        test_with_bearish_data()
        
        print("\n" + "=" * 60)
        print("🎉 All tests completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
