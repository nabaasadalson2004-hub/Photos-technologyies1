# Photos-Technologies - STRATEGY
# SHORT ONLY | Smart DCA | Leverage AUTO | MAX 10x | 15% per signal | <3% | 24/7

import ccxt
import time
import os
import math
from binance.client import Client

API_KEY = os.getenv('API_KEY', '')
API_SECRET = os.getenv('API_SECRET', '')

client = Client(API_KEY, API_SECRET, testnet=False)
client.FUTURES_URL = 'https://demo-fapi.binance.com'
exchange = ccxt.binance({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'options': {'defaultType': 'future'},
})
exchange.set_sandbox_mode(False)
exchange.urls['api']['public'] = 'https://demo-fapi.binance.com/fapi/v1'
exchange.urls['api']['private'] = 'https://demo-fapi.binance.com/fapi/v1'

PAIRS = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT']
CAPITAL_PERCENT = 0.15
AUTO_LEVERAGE = True
DEFAULT_LEVERAGE = 5
MAX_LEVERAGE = 10
MAX_SIGNAL_AGE = 60
MAX_SIGNAL_PERCENT = 3.0
AUTO_TRANSFER_LIMIT = 100
BOT_NAME = "Photos-Technologies"

# --- AUTO SIGNAL ---
COINS = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT', 'XRP/USDT', 'DOGE/USDT']
MAX_TRADES_PER_DAY = 6
trades_today = 0
last_trade_time = {}

def get_futures_balance():
    try:
        bal = exchange.fetch_balance()
        return bal['total'].get('USDT', 0)
    except Exception as e:
        print(f"Balance error: {e}")
        return 0

def smart_dca_entries(entry_price, total_usdt):
    levels = [
        {'price': entry_price, 'percent': 0.50},
        {'price': entry_price * 1.01, 'percent': 0.30},
        {'price': entry_price * 1.02, 'percent': 0.20},
    ]
    return [{'price': round(l['price'], 2), 'amount_usdt': total_usdt * l['percent']} for l in levels]

def auto_fill_leverage_from_dca(signal):
    try:
        entry = signal['entry']
        sl = signal['sl']
        risk_pct = abs(sl - entry) / entry * 100
        if risk_pct == 0:
            return DEFAULT_LEVERAGE
        calc = 3.0 / risk_pct
        lev = int(math.ceil(calc))
        lev = max(1, min(lev, MAX_LEVERAGE))
        print(f"⚡ AUTO Leverage: Entry {entry} SL {sl} Risk {risk_pct:.2f}% -> {lev}x")
        return lev
    except Exception as e:
        print(f"Auto leverage error: {e}, using {DEFAULT_LEVERAGE}x")
        return DEFAULT_LEVERAGE

def open_short_with_tp_sl(signal):
    balance = get_futures_balance()
    amount_usdt = balance * CAPITAL_PERCENT
    print(f"\n--- {BOT_NAME} ---")
    print(f"Balance: {balance} USDT | Using 15%: {amount_usdt} USDT for {signal['pair']}")
    if not signal.get('tp') or not signal.get('sl'):
        print("❌ NO TP/SL - WILL NOT TRADE!")
        return None
    if AUTO_LEVERAGE:
        leverage_to_use = auto_fill_leverage_from_dca(signal)
    else:
        leverage_to_use = DEFAULT_LEVERAGE
    try:
        exchange.set_leverage(leverage_to_use, signal['pair'])
        print(f"✅ Leverage Auto-Filled to {leverage_to_use}x for {signal['pair']}")
    except Exception as e:
        print(f"Leverage set failed: {e}")
    dca_levels = smart_dca_entries(signal['entry'], amount_usdt)
    print(f"Smart DCA: {dca_levels} | Leverage: {leverage_to_use}x")
    for level in dca_levels:
        qty = level['amount_usdt'] / level['price']
        try:
            exchange.create_limit_order(signal['pair'], 'sell', qty, level['price'])
            print(f"✅ DCA SHORT: {qty} @ {level['price']} | Lev {leverage_to_use}x")
        except Exception as e:
            print(f"DCA failed: {e}")
    total_qty = amount_usdt / signal['entry']
    try:
        exchange.create_order(signal['pair'], 'TAKE_PROFIT_MARKET', 'buy', total_qty, None, {'stopPrice': signal['tp']})
        print(f"✅ TP set at {signal['tp']}")
        exchange.create_order(signal['pair'], 'STOP_MARKET', 'buy', total_qty, None, {'stopPrice': signal['sl']})
        print(f"✅ SL set at {signal['sl']}")
    except Exception as e:
        print(f"TP/SL failed: {e} - CANCELLING FOR SAFETY")
        try:
            exchange.cancel_all_orders(signal['pair'])
        except:
            pass
        return None
    return True

def auto_transfer_to_spot():
    balance = get_futures_balance()
    if balance > AUTO_TRANSFER_LIMIT:
        excess = balance - AUTO_TRANSFER_LIMIT
        print(f"💰 Balance {balance} > 100 USDT. Transferring {excess} USDT to Spot...")
        try:
            exchange.transfer('USDT', excess, 'future', 'spot')
            print(f"✅ Transferred {excess} USDT to Spot")
        except Exception as e:
            print(f"Transfer failed: {e}")

def get_signal(symbol):
    candles = exchange.fetch_ohlcv(symbol, '15m', limit=50)
    closes = [c[4] for c in candles]
    highs = [c[2] for c in candles]
    lows = [c[3] for c in candles]
    price = closes[-1]
    ema = sum(closes[-20:]) / 20
    gains = 0
    losses = 0
    for i in range(-14, 0):
        diff = closes[i] - closes[i-1]
        if diff > 0:
            gains += diff
        else:
            losses += -diff
    avg_gain = gains / 14
    avg_loss = losses / 14
    if avg_loss == 0:
        rsi = 100
    else:
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
    atr = sum([highs[i] - lows[i] for i in range(-14, 0)]) / 14
    atr_pct = (atr / price) * 100
    sl_dist_pct = max(0.5, min(atr_pct, 2.5))
    tp_dist_pct = sl_dist_pct * 1.5
    if tp_dist_pct > 2.9:
        tp_dist_pct = 2.9
    tp = price * (1 - tp_dist_pct / 100)
    sl = price * (1 + sl_dist_pct / 100)
    leverage = int(10 / (sl_dist_pct * 2))
    leverage = max(1, min(leverage, 10))
    print(f"{symbol} Price {price} EMA {ema:.2f} RSI {rsi:.1f} TP {tp_dist_pct:.2f}% SL {sl_dist_pct:.2f}% LEV {leverage}x", flush=True)
    if price < ema and rsi > 65:
        return {'pair': symbol, 'entry': price, 'tp': tp, 'sl': sl, 'leverage': leverage, 'direction': 'short'}
    return None

def scan_all():
    global trades_today
    now = time.time()
    for symbol in COINS:
        if trades_today >= 6:
            print("6 trades done today", flush=True)
            return
        if symbol in last_trade_time and (now - last_trade_time[symbol]) < 7200:
            continue
        try:
            signal = get_signal(symbol)
        except Exception as e:
            print(f"Scan error {symbol}: {e}", flush=True)
            continue
        if signal:
            print(f"✅ {trades_today+1}/6 {symbol} SHORT {signal['entry']} TP {signal['tp']} SL {signal['sl']} LEV {signal['leverage']}x", flush=True)
            open_short_with_tp_sl(signal)
            last_trade_time[symbol] = now
            trades_today += 1

def main_loop():
    print(f"🤖 {BOT_NAME} Started - SHORT ONLY - 24/7 - Smart!")
    while True:
        try:
            scan_all()
        except Exception as e:
            print(f"Error: {e}", flush=True)
        print("Sleeping 60s... Bot working 24/7", flush=True)
        time.sleep(60)

if __name__ == "__main__":
    main_loop()
