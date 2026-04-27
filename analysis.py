"""Technical analysis module for calculating trading indicators."""

import pandas as pd
import numpy as np
from config import (
    RSI_PERIOD, RSI_OVERBOUGHT, RSI_OVERSOLD,
    MACD_FAST, MACD_SLOW, MACD_SIGNAL,
    EMA_SHORT, EMA_LONG, VOLUME_SPIKE_THRESHOLD
)


class TechnicalAnalyzer:
    """Handles all technical analysis calculations."""

    def __init__(self):
        self.df = None

    def load_candles(self, candles):
        """
        Load candle data into DataFrame.
        Expected format: list of dicts with keys:
        - time, open, high, low, close, volume, quote_asset_volume
        """
        df = pd.DataFrame(candles)
        df['time'] = pd.to_datetime(df['time'], unit='ms')
        df['open'] = pd.to_numeric(df['open'], errors='coerce')
        df['high'] = pd.to_numeric(df['high'], errors='coerce')
        df['low'] = pd.to_numeric(df['low'], errors='coerce')
        df['close'] = pd.to_numeric(df['close'], errors='coerce')
        df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
        df['quote_asset_volume'] = pd.to_numeric(df['quote_asset_volume'], errors='coerce')
        self.df = df.sort_values('time').reset_index(drop=True)
        return self.df

    def calculate_rsi(self, period=RSI_PERIOD):
        """Calculate Relative Strength Index."""
        if self.df is None or len(self.df) < period:
            return None

        delta = self.df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi.iloc[-1]

    def calculate_macd(self):
        """Calculate MACD (Moving Average Convergence Divergence)."""
        if self.df is None or len(self.df) < MACD_SLOW:
            return None, None, None

        ema_fast = self.df['close'].ewm(span=MACD_FAST).mean()
        ema_slow = self.df['close'].ewm(span=MACD_SLOW).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=MACD_SIGNAL).mean()
        histogram = macd_line - signal_line

        return macd_line.iloc[-1], signal_line.iloc[-1], histogram.iloc[-1]

    def calculate_ema(self, period):
        """Calculate Exponential Moving Average."""
        if self.df is None or len(self.df) < period:
            return None
        return self.df['close'].ewm(span=period).mean().iloc[-1]

    def calculate_ema_short(self):
        """Calculate short-term EMA."""
        return self.calculate_ema(EMA_SHORT)

    def calculate_ema_long(self):
        """Calculate long-term EMA."""
        return self.calculate_ema(EMA_LONG)

    def calculate_volume_spike(self):
        """Detect if current volume is spiking above average."""
        if self.df is None or len(self.df) < 20:
            return False, 1.0

        avg_volume = self.df['volume'].iloc[-20:].mean()
        current_volume = self.df['volume'].iloc[-1]
        spike_ratio = current_volume / avg_volume if avg_volume > 0 else 1.0
        is_spike = spike_ratio > VOLUME_SPIKE_THRESHOLD
        return is_spike, spike_ratio

    def calculate_trend(self):
        """Determine trend direction: bullish, bearish, or sideways."""
        if self.df is None or len(self.df) < EMA_LONG:
            return 'unknown'

        ema_short = self.calculate_ema_short()
        ema_long = self.calculate_ema_long()
        close = self.df['close'].iloc[-1]

        if ema_short is None or ema_long is None:
            return 'unknown'

        # Trend logic
        if ema_short > ema_long and close > ema_short:
            return 'bullish'
        elif ema_short < ema_long and close < ema_short:
            return 'bearish'
        else:
            return 'sideways'

    def detect_breakout(self):
        """Detect potential breakout or reversal."""
        if self.df is None or len(self.df) < 5:
            return False, 'none'

        # Check for breakout above/below 20-period high/low
        high_20 = self.df['high'].iloc[-20:].max()
        low_20 = self.df['low'].iloc[-20:].min()
        current_close = self.df['close'].iloc[-1]
        prev_close = self.df['close'].iloc[-2]

        # Breakout above resistance
        if prev_close <= high_20 and current_close > high_20:
            return True, 'breakout_up'

        # Breakout below support
        if prev_close >= low_20 and current_close < low_20:
            return True, 'breakout_down'

        return False, 'none'

    def calculate_atr(self, period=14):
        """Calculate Average True Range for volatility-based stops."""
        if self.df is None or len(self.df) < period:
            return None

        high = self.df['high']
        low = self.df['low']
        close = self.df['close'].shift()

        tr1 = high - low
        tr2 = abs(high - close)
        tr3 = abs(low - close)
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr.iloc[-1]

    def calculate_bollinger_bands(self, period=20, std_dev=2):
        """Calculate Bollinger Bands for volatility analysis."""
        if self.df is None or len(self.df) < period:
            return None, None, None

        sma = self.df['close'].rolling(window=period).mean()
        std = self.df['close'].rolling(window=period).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)

        return upper_band.iloc[-1], sma.iloc[-1], lower_band.iloc[-1]

    def calculate_support_resistance(self):
        """Calculate support and resistance levels using recent highs/lows."""
        if self.df is None or len(self.df) < 20:
            return None, None

        # Resistance: highest point in last 20 candles
        resistance = self.df['high'].iloc[-20:].max()
        # Support: lowest point in last 20 candles
        support = self.df['low'].iloc[-20:].min()

        return support, resistance

    def calculate_fibonacci_levels(self):
        """Calculate Fibonacci retracement levels from recent swing."""
        if self.df is None or len(self.df) < 30:
            return None, None, None

        # Find recent high and low in last 30 candles
        recent_high = self.df['high'].iloc[-30:].max()
        recent_low = self.df['low'].iloc[-30:].min()
        diff = recent_high - recent_low

        # Fibonacci levels: 0.382, 0.618, 0.786
        fib_382 = recent_high - (diff * 0.382)
        fib_618 = recent_high - (diff * 0.618)
        fib_786 = recent_high - (diff * 0.786)

        return fib_382, fib_618, fib_786

    def generate_trading_levels(self):
        """Generate entry, TP, and SL levels for optimal short-term trading."""
        if self.df is None or len(self.df) < 21:
            return None

        current_price = self.df['close'].iloc[-1]
        atr = self.calculate_atr()
        upper_bb, middle_bb, lower_bb = self.calculate_bollinger_bands()
        support, resistance = self.calculate_support_resistance()
        rsi = self.calculate_rsi()
        macd_line, signal_line, histogram = self.calculate_macd()

        if atr is None or support is None:
            return None

        # Determine trade direction based on multiple signals
        trend = self.calculate_trend()
        ema_short = self.calculate_ema_short()
        ema_long = self.calculate_ema_long()

        levels = {}

        # ===== LONG STRATEGY =====
        if trend == 'bullish' and ema_short > ema_long:
            # Entry: On pullback to 9-EMA or support level
            entry_long = max(ema_short, support)

            # Take Profit: Multiple levels
            tp1_long = current_price + (atr * 1.5)  # 1.5x ATR
            tp2_long = current_price + (atr * 2.5)  # 2.5x ATR
            tp3_long = resistance  # Resistance level

            # Stop Loss: Below support and ATR
            sl_long = min(support - (atr * 0.5), lower_bb)

            levels['long'] = {
                'entry': round(entry_long, 8),
                'tp1': round(tp1_long, 8),
                'tp2': round(tp2_long, 8),
                'tp3': round(tp3_long, 8),
                'sl': round(sl_long, 8),
                'risk_reward_1': round((tp1_long - entry_long) / (entry_long - sl_long), 2) if entry_long != sl_long else 0,
                'risk_reward_2': round((tp2_long - entry_long) / (entry_long - sl_long), 2) if entry_long != sl_long else 0,
                'risk_reward_3': round((tp3_long - entry_long) / (entry_long - sl_long), 2) if entry_long != sl_long else 0,
            }

        # ===== SHORT STRATEGY =====
        if trend == 'bearish' and ema_short < ema_long:
            # Entry: On bounce to 9-EMA or resistance level
            entry_short = min(ema_short, resistance)

            # Take Profit: Multiple levels (downside)
            tp1_short = current_price - (atr * 1.5)
            tp2_short = current_price - (atr * 2.5)
            tp3_short = support

            # Stop Loss: Above resistance and ATR
            sl_short = max(resistance + (atr * 0.5), upper_bb)

            levels['short'] = {
                'entry': round(entry_short, 8),
                'tp1': round(tp1_short, 8),
                'tp2': round(tp2_short, 8),
                'tp3': round(tp3_short, 8),
                'sl': round(sl_short, 8),
                'risk_reward_1': round((entry_short - tp1_short) / (sl_short - entry_short), 2) if sl_short != entry_short else 0,
                'risk_reward_2': round((entry_short - tp2_short) / (sl_short - entry_short), 2) if sl_short != entry_short else 0,
                'risk_reward_3': round((entry_short - tp3_short) / (sl_short - entry_short), 2) if sl_short != entry_short else 0,
            }

        # ===== Scalp Strategy (Range Trading) =====
        if trend == 'sideways':
            # Buy at support, sell at resistance
            scalp_entry_buy = support + (atr * 0.25)
            scalp_entry_sell = resistance - (atr * 0.25)

            levels['scalp_buy'] = {
                'entry': round(scalp_entry_buy, 8),
                'tp': round(resistance, 8),
                'sl': round(support - atr, 8),
                'profit_potential': round(((resistance - scalp_entry_buy) / scalp_entry_buy * 100), 2)
            }

            levels['scalp_sell'] = {
                'entry': round(scalp_entry_sell, 8),
                'tp': round(support, 8),
                'sl': round(resistance + atr, 8),
                'profit_potential': round(((scalp_entry_sell - support) / scalp_entry_sell * 100), 2)
            }

        levels['support'] = round(support, 8)
        levels['resistance'] = round(resistance, 8)
        levels['atr'] = round(atr, 8)
        levels['current_price'] = round(current_price, 8)
        levels['bollinger_upper'] = round(upper_bb, 8) if upper_bb else None
        levels['bollinger_middle'] = round(middle_bb, 8) if middle_bb else None
        levels['bollinger_lower'] = round(lower_bb, 8) if lower_bb else None

        return levels

    def generate_signal(self):
        """
        Generate BUY/SELL/HOLD signal with reasoning.
        Returns: {signal, confidence, reasoning, indicators}
        """
        if self.df is None or len(self.df) < EMA_LONG:
            return {
                'signal': 'HOLD',
                'confidence': 0.0,
                'reasoning': 'Insufficient data for analysis',
                'indicators': {}
            }

        # Calculate all indicators
        rsi = self.calculate_rsi()
        macd_line, signal_line, histogram = self.calculate_macd()
        ema_short = self.calculate_ema_short()
        ema_long = self.calculate_ema_long()
        volume_spike, spike_ratio = self.calculate_volume_spike()
        trend = self.calculate_trend()
        breakout_detected, breakout_type = self.detect_breakout()
        current_price = self.df['close'].iloc[-1]

        # Initialize signal components
        buy_signals = 0
        sell_signals = 0
        reasoning_points = []

        # RSI analysis
        if rsi is not None:
            if rsi < RSI_OVERSOLD:
                buy_signals += 1
                reasoning_points.append(f"RSI {rsi:.2f} - Oversold (< {RSI_OVERSOLD})")
            elif rsi > RSI_OVERBOUGHT:
                sell_signals += 1
                reasoning_points.append(f"RSI {rsi:.2f} - Overbought (> {RSI_OVERBOUGHT})")

        # MACD analysis
        if macd_line is not None and signal_line is not None and histogram is not None:
            if histogram > 0 and macd_line > signal_line:
                buy_signals += 1
                reasoning_points.append(f"MACD positive - Upward momentum")
            elif histogram < 0 and macd_line < signal_line:
                sell_signals += 1
                reasoning_points.append(f"MACD negative - Downward momentum")

        # EMA analysis
        if ema_short is not None and ema_long is not None:
            if current_price > ema_short > ema_long:
                buy_signals += 1
                reasoning_points.append(f"Price above EMA(9) above EMA(21) - Uptrend")
            elif current_price < ema_short < ema_long:
                sell_signals += 1
                reasoning_points.append(f"Price below EMA(9) below EMA(21) - Downtrend")

        # Volume spike analysis
        if volume_spike:
            if trend == 'bullish':
                buy_signals += 1
                reasoning_points.append(f"Volume spike ({spike_ratio:.2f}x) with bullish trend")
            elif trend == 'bearish':
                sell_signals += 1
                reasoning_points.append(f"Volume spike ({spike_ratio:.2f}x) with bearish trend")

        # Breakout analysis
        if breakout_detected:
            if breakout_type == 'breakout_up':
                buy_signals += 1
                reasoning_points.append("Breakout above 20-period resistance")
            elif breakout_type == 'breakout_down':
                sell_signals += 1
                reasoning_points.append("Breakout below 20-period support")

        # Determine signal and confidence
        total_signals = buy_signals + sell_signals
        if total_signals == 0:
            signal = 'HOLD'
            confidence = 0.0
            reasoning_points.append("No clear signals - Market consolidation")
        else:
            confidence = max(buy_signals, sell_signals) / total_signals

            if buy_signals > sell_signals:
                signal = 'BUY'
                reasoning_points.append(f"✓ BUY signal - Short-term upside likely ({confidence:.0%} confidence)")
            elif sell_signals > buy_signals:
                signal = 'SELL'
                reasoning_points.append(f"✓ SELL signal - Short-term downside likely ({confidence:.0%} confidence)")
            else:
                signal = 'HOLD'
                reasoning_points.append("Mixed signals - Uncertain direction")

        # Compile indicators
        indicators = {
            'rsi': rsi,
            'macd_line': macd_line,
            'signal_line': signal_line,
            'macd_histogram': histogram,
            'ema_short': ema_short,
            'ema_long': ema_long,
            'trend': trend,
            'volume_spike': volume_spike,
            'volume_spike_ratio': spike_ratio,
            'breakout_detected': breakout_detected,
            'breakout_type': breakout_type,
            'current_price': current_price
        }

        # Generate trading levels with entry/TP/SL
        trading_levels = self.generate_trading_levels()

        return {
            'signal': signal,
            'confidence': confidence,
            'reasoning': ' | '.join(reasoning_points),
            'indicators': indicators,
            'trading_levels': trading_levels
        }

    def get_price_stats(self):
        """Get price statistics for the current candle set."""
        if self.df is None or len(self.df) == 0:
            return None

        return {
            'current_price': self.df['close'].iloc[-1],
            'high_24h': self.df['high'].max(),
            'low_24h': self.df['low'].min(),
            'avg_price': self.df['close'].mean(),
            'price_change': self.df['close'].iloc[-1] - self.df['close'].iloc[0],
            'price_change_percent': ((self.df['close'].iloc[-1] - self.df['close'].iloc[0]) / self.df['close'].iloc[0] * 100)
        }
