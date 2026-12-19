# Photos-Technologies - STRATEGY v2
# SHORT ONLY | 8 Coins | <3% in 2hrs | Smart DCA | Auto Leverage MAX 10x | 15% | Demo
import ccxt, time, os, math, json, threading
from datetime import datetime

API_KEY = os.getenv('BINANCE_API_KEY', os.getenv('API_KEY', ''))
API_SECRET = os.getenv('BINANCE_SECRET', os.getenv('API_SECRET', ''))

exchange = ccxt.binance({
    'apiKey': API_KEY,
    'secret': API_SECRET,
    'enableRateLimit': True,
    'options': {'defaultType': 'future'},
})
# DEMO FEATURES
exchange.urls['api']['public'] = 'https://demo-fapi.binance.com/fapi/v1'
exchange.urls['api']['private'] = 'https://demo-fapi.binance.com/fapi/v1'

COINS = ['BTC/USDT:USDT','ETH/USDT:USDT','SOL/USDT:USDT','BNB/USDT:USDT','XRP/USDT:USDT','DOGE/USDT:USDT','TRX/USDT:USDT','ADA/USDT:USDT']
CAPITAL_PERCENT = 0.15
MAX_LEVERAGE = 10
DEFAULT_LEVERAGE = 5
MAX_TRADES_PER_DAY = 6
BOT_NAME = "Photos-Technologies"
POSITIONS_FILE = "open_positions.json"
trades_today = 0
last_trade_time = {}
trade_date = datetime.now().date()

def save_open_time(symbol):
    data = {}
    if os.path.exists(POSITIONS_FILE):
        try: data = json.load(open(POSITIONS_FILE))
        except: data = {}
    data[symbol] = str(datetime.now())
    json.dump(data, open(POSITIONS_FILE, "w"))

def check_flip_after_24h():
    if not os.path.exists(POSITIONS_FILE): return
    try:
        data = json.load(open(POSITIONS_FILE))
        for pos in exchange.fetch_positions():
            symbol = pos['symbol']
            contracts = float(pos.get('contracts') or 0)
            if contracts > 0 and pos.get('side') == 'short' and symbol in data:
                hours = (datetime.now() - datetime.fromisoformat(data[symbol])).total_seconds() / 3600
                if hours >= 24:
                    print(f"{symbol} SHORT {hours:.1f}h - FLIPPING TO LONG", flush=True)
                    exchange.create_market_buy_order(symbol, contracts)
                    time.sleep(2)
                    exchange.create_market_buy_order(symbol, contracts)
                    del data[symbol]
                    json.dump(data, open(POSITIONS_FILE, "w"))
    except Exception as e:
        print(f"Flip error: {e}", flush=True)

def get_balance():
    try:
        return float(exchange.fetch_balance()['total'].get('USDT', 0))
    except Exception as e:
        print(f"Balance error: {e}", flush=True)
        return 0

def auto_leverage(entry, sl):
    risk_pct = abs(sl - entry) / entry * 100
    if risk_pct == 0: return DEFAULT_LEVERAGE
    lev = int(math.ceil(3.0 / risk_pct))
    return max(1, min(lev, MAX_LEVERAGE))

def open_short(signal):
    balance = get_balance()
    amount_usdt = balance * CAPITAL_PERCENT
    symbol = signal['pair']
    print(f"\n--- {BOT_NAME} --- Balance {balance:.2f} | 15% = {amount_usdt:.2f} USDT | {symbol}", flush=True)
    if balance <= 0 or amount_usdt < 5:
        print("Balance too low, skip", flush=True); return None
    if not signal.get('tp') or not signal.get('sl'):
        print("NO TP/SL - WILL NOT TRADE", flush=True); return None

    leverage = auto_leverage(signal['entry'], signal['sl'])
    try:
        exchange.set_leverage(leverage, symbol)
        print(f"Auto Leverage: {leverage}x", flush=True)
    except Exception as e:
        print(f"Leverage failed: {e}", flush=True)

    # Smart DCA limits: 50% now, 30% at +1%, 20% at +2%
    dca = [
        (signal['entry'], 0.50),
        (signal['entry'] * 1.01, 0.30),
        (signal['entry'] * 1.02, 0.20),
    ]
    for price, pct in dca:
        qty = (amount_usdt * pct * leverage) / price
        try:
            qty = float(exchange.amount_to_precision(symbol, qty))
            price = float(exchange.price_to_precision(symbol, price))
            exchange.create_limit_order(symbol, 'sell', qty, price)
            print(f"DCA SHORT {qty} @ {price} ({int(pct*100)}%)", flush=True)
        except Exception as e:
            print(f"DCA failed: {e}", flush=True)

    total_qty = float(exchange.amount_to_precision(symbol, (amount_usdt * leverage) / signal['entry']))
    tp = float(exchange.price_to_precision(symbol, signal['tp']))
    sl = float(exchange.price_to_precision(symbol, signal['sl']))
    try:
        exchange.create_order(symbol, 'TAKE_PROFIT_MARKET', 'buy', total_qty, None, {'stopPrice': tp, 'reduceOnly': True})
        print(f"TP set {tp}", flush=True)
        exchange.create_order(symbol, 'STOP_MARKET', 'buy', total_qty, None, {'stopPrice': sl, 'reduceOnly': True})
        print(f"SL set {sl}", flush=True)
        save_open_time(symbol)
    except Exception as e:
        print(f"TP/SL failed: {e} - cancelling for safety", flush=True)
        try: exchange.cancel_all_orders(symbol)
        except: pass
        return None
    return True

def get_signal(symbol):
    candles = exchange.fetch_ohlcv(symbol, '15m', limit=50)
    closes = [c[4] for c in candles]
    highs = [c[2] for c in candles]
    lows = [c[3] for c in candles]
    price = closes[-1]

    # 2hrs = 8 candles of 15m. Must be < 3% move
    price_2h_ago = closes[-9]
    move_2h_pct = abs(price - price_2h_ago) / price_2h_ago * 100

    ema = sum(closes[-20:]) / 20
    gains = losses = 0
    for i in range(-14, 0):
        diff = closes[i] - closes[i-1]
        if diff > 0: gains += diff
        else: losses += -diff
    avg_gain, avg_loss = gains/14, losses/14
    rsi = 100 if avg_loss == 0 else 100 - (100 / (1 + avg_gain/avg_loss))

    atr = sum(highs[i]-lows[i] for i in range(-14,0)) / 14
    atr_pct = atr / price * 100
    sl_pct = max(0.5, min(atr_pct, 2.5))
    tp_pct = min(sl_pct * 1.5, 2.9)
    tp = price * (1 - tp_pct/100)
    sl = price * (1 + sl_pct/100)
    lev = auto_leverage(price, sl)

    print(f"{symbol} Price {price} 2hMove {move_2h_pct:.2f}% EMA {ema:.4f} RSI {rsi:.1f} TP {tp_pct:.2f}% SL {sl_pct:.2f}% LEV {lev}x", flush=True)

    if move_2h_pct >= 3.0:
        print(f"{symbol} SKIP - moved {move_2h_pct:.2f}% in 2hrs (>=3%)", flush=True)
        return None
    if price < ema and rsi > 65:
        return {'pair': symbol, 'entry': price, 'tp': tp, 'sl': sl, 'leverage': lev}
    return None

def scan_all():
    global trades_today, trade_date
    if datetime.now().date() != trade_date:
        trades_today = 0
        trade_date = datetime.now().date()
    check_flip_after_24h()
    now = time.time()
    for symbol in COINS:
        if trades_today >= MAX_TRADES_PER_DAY:
            print("6 trades done today", flush=True); return
        if symbol in last_trade_time and now - last_trade_time[symbol] < 7200:
            continue
        try:
            signal = get_signal(symbol)
        except Exception as e:
            print(f"Scan error {symbol}: {e}", flush=True); continue
        if signal:
            print(f"SIGNAL {trades_today+1}/6 {symbol} SHORT {signal['entry']} TP {signal['tp']} SL {signal['sl']}", flush=True)
            if open_short(signal):
                last_trade_time[symbol] = now
                trades_today += 1

def run_bot():
    print(f"{BOT_NAME} Started - 8 Coins - SHORT ONLY - DEMO - 24/7", flush=True)
    print(f"Coins: {COINS}", flush=True)
    while True:
        try: scan_all()
        except Exception as e: print(f"Error: {e}", flush=True)
        print("Sleeping 60s...", flush=True)
        time.sleep(60)

def start_bot_thread():
    t = threading.Thread(target=run_bot, daemon=True)
    t.start()
    return t

def main_loop():
    run_bot()

if __name__ == "__main__":
    main_loop()
