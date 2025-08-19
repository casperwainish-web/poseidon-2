app='Hello Heroes'
print(app)


Price Action AI Trading Bot with Order Blocks, Engulfing Filters, and Risk Management

import MetaTrader5 as mt5 import pandas as pd import numpy as np import time import pytz from datetime import datetime, timedelta import matplotlib.pyplot as plt

Configs

SYMBOLS = ["USDJPY", "AUDUSD"] TIMEFRAME = mt5.TIMEFRAME_H1  # Can be changed to H4 or D1 RR_RATIO = 4  # Risk to Reward 1:4 RISK_PERCENT = 1  # Risk 1% of balance per trade ACCOUNT_BALANCE = 1000  # Replace with dynamic fetch if live

Connect to MT5

mt5.initialize()

Function to fetch historical data

def get_data(symbol, timeframe, bars=500): rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars) df = pd.DataFrame(rates) df['time'] = pd.to_datetime(df['time'], unit='s') return df

Trend detection via HH/HL or LL/LH

def detect_trend(df): highs = df['high'].rolling(window=3).max() lows = df['low'].rolling(window=3).min() if highs.iloc[-1] > highs.iloc[-3] and lows.iloc[-1] > lows.iloc[-3]: return "uptrend" elif highs.iloc[-1] < highs.iloc[-3] and lows.iloc[-1] < lows.iloc[-3]: return "downtrend" else: return "sideways"

Order block detection (last strong candle before move)

def detect_order_block(df, trend): if trend == "uptrend": for i in range(len(df)-3, 0, -1): if df['open'][i] > df['close'][i]: return df['low'][i]  # Demand zone elif trend == "downtrend": for i in range(len(df)-3, 0, -1): if df['open'][i] < df['close'][i]: return df['high'][i]  # Supply zone return None

Engulfing pattern filter

def is_bullish_engulfing(df): return df['close'].iloc[-1] > df['open'].iloc[-1] and df['open'].iloc[-1] < df['close'].iloc[-2]

def is_bearish_engulfing(df): return df['close'].iloc[-1] < df['open'].iloc[-1] and df['open'].iloc[-1] > df['close'].iloc[-2]

Risk-adjusted lot size

def calculate_lot_size(entry, stop_loss): pip_risk = abs(entry - stop_loss) risk_amount = ACCOUNT_BALANCE * (RISK_PERCENT / 100) lot_size = risk_amount / pip_risk if pip_risk != 0 else 0.01 return round(min(max(lot_size, 0.01), 10), 2)

Simulate trade

def simulate_trade(df, trend, entry_price, stop_loss): rr_distance = abs(entry_price - stop_loss) * RR_RATIO take_profit = entry_price + rr_distance if trend == "uptrend" else entry_price - rr_distance result = "TP" if (trend == "uptrend" and df['high'].iloc[-1] >= take_profit) or 
(trend == "downtrend" and df['low'].iloc[-1] <= take_profit) else "SL" return take_profit, result

Plotting function

def plot_trade(df, entry, sl, tp, result, symbol): plt.figure(figsize=(10,5)) plt.plot(df['time'], df['close'], label="Price") plt.axhline(entry, color='blue', linestyle='--', label="Entry") plt.axhline(sl, color='red', linestyle='--', label="Stop Loss") plt.axhline(tp, color='green', linestyle='--', label="Take Profit") plt.title(f"{symbol} Trade Result: {result}") plt.legend() plt.grid() plt.show()

Main trading logic

for symbol in SYMBOLS: df = get_data(symbol, TIMEFRAME) trend = detect_trend(df) ob_price = detect_order_block(df, trend)

if ob_price:
    current_price = df['close'].iloc[-1]
    if trend == "uptrend" and current_price <= ob_price and is_bullish_engulfing(df):
        entry = current_price
        sl = ob_price - (10 * 0.01)
        tp, result = simulate_trade(df, trend, entry, sl)
        lot = calculate_lot_size(entry, sl)
        print(f"BUY {symbol}: Entry={entry}, SL={sl}, TP={tp}, Result={result}, Lot={lot}")
        plot_trade(df, entry, sl, tp, result, symbol)

    elif trend == "downtrend" and current_price >= ob_price and is_bearish_engulfing(df):
        entry = current_price
        sl = ob_price + (10 * 0.01)
        tp, result = simulate_trade(df, trend, entry, sl)
        lot = calculate_lot_size(entry, sl)
        print(f"SELL {symbol}: Entry={entry}, SL={sl}, TP={tp}, Result={result}, Lot={lot}")
        plot_trade(df, entry, sl, tp, result, symbol)

mt5.shutdown()

