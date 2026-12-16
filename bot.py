# bot.py - Photos-Technologies - STRATEGY
# SHORT ONLY | Smart DCA | Leverage AUTO-FILL from Open Smart DCA | MAX 10x
# 15% per signal | Signal < 1 Hour | Signal < 3% | Futures | 24/7
# Run: python bot.py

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

# DEMO MODE - New Binance Demo for bots
exchange.set_sandbox_mode(False)
exchange.urls['api']['public'] = 'https://demo-fapi.binance.com/fapi/v1'
exchange.urls['api']['private'] = 'https://demo-fapi.binance.com/fapi/v1'
# --- 2. YOUR STRATEGY RULES ---
PAIRS = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'BNB/USDT']
CAPITAL_PERCENT = 0.15  # 15% per signal
AUTO_LEVERAGE = True  # Leverage auto-fills from Open Smart DCA
DEFAULT_LEVERAGE = 5  # If auto fails, use 5x
MAX_LEVERAGE = 10  # NEVER above 10x - As you told me
MAX_SIGNAL_AGE = 60  # Signal < 1 Hour
MAX_SIGNAL_PERCENT = 3.0  # Signal < 3%
AUTO_TRANSFER_LIMIT = 100  # If > 100 USDT, move excess to Spot
BOT_NAME = "Photos-Technologies"

# --- 3. SIGNALS ---
def get_signals():
    return [
        {'pair': 'BTC/USDT', 'entry': 97000, 'tp': 94090, 'sl': 99910, 'age_min': 20, 'signal_pct': 2.5, 'direction': 'short'},
        {'pair': 'ETH/USDT', 'entry': 3400, 'tp': 3298, 'sl': 3502, 'age_min': 10, 'signal_pct': 1.8, 'direction': 'short'},
    ]

def is_signal_valid(signal):
    # Signal < 1 Hour
    if signal['age_min'] > MAX_SIGNAL_AGE:
        print(f"❌ Too old: {signal['pair']} {signal['age_min']}min")
        return False
    # Signal < 3%
    if signal['signal_pct'] > MAX_SIGNAL_PERCENT:
        print(f"❌ Over 3%: {signal['pair']} {signal['signal_pct']}%")
        return False
    # SHORT ONLY
    if signal['direction'] != 'short':
        print(f"❌ Not SHORT, skip: {signal['pair']}")
        return False
    return True

def get_futures_balance():
    try:
        bal = exchange.fetch_balance()
        return bal['total'].get('USDT', 0)
    except Exception as e:
        print(f"Balance error: {e}")
        return 0

def smart_dca_entries(entry_price, total_usdt):
    # Smart DCA for SHORT: 50% + 30% + 20%
    levels = [
        {'price': entry_price, 'percent': 0.50},
        {'price': entry_price * 1.01, 'percent': 0.30},
        {'price': entry_price * 1.02, 'percent': 0.20},
    ]
    return [{'price': round(l['price'], 2), 'amount_usdt': total_usdt * l['percent']} for l in levels]

# --- LEVERAGE AUTO-FILL FROM OPEN SMART DCA ---
def auto_fill_leverage_from_dca(signal):
    """
    Leverage is auto-filled from the Open Smart DCA.
    It reads Entry and SL from the signal you are opening.
    Formula: Leverage = 3 / Risk%
    Example: Entry 97000, SL 99910 = 3% risk -> 1x
             Entry 97000, SL 97970 = 1% risk -> 3x
             Entry 97000, SL 97291 = 0.3% risk -> 10x (capped)
    Never below 1x, never above 10x.
    """
    try:
        entry = signal['entry']
        sl = signal['sl']
        risk_pct = abs(sl - entry) / entry * 100
        if risk_pct == 0:
            return DEFAULT_LEVERAGE
        calc = 3.0 / risk_pct
        lev = int(math.ceil(calc))
        lev = max(1, min(lev, MAX_LEVERAGE))
        print(f"⚡ AUTO Leverage from Open Smart DCA: Entry {entry} SL {sl} Risk {risk_pct:.2f}% -> {lev}x")
        return lev
    except Exception as e:
        print(f"Auto leverage error: {e}, using {DEFAULT_LEVERAGE}x")
        return DEFAULT_LEVERAGE

def open_short_with_tp_sl(signal):
    balance = get_futures_balance()
    amount_usdt = balance * CAPITAL_PERCENT
    print(f"\n--- {BOT_NAME} ---")
    print(f"Balance: {balance} USDT | Using 15%: {amount_usdt} USDT for {signal['pair']}")

    # NEVER trade without TP/SL
    if not signal.get('tp') or not signal.get('sl'):
        print("❌ NO TP/SL - WILL NOT TRADE!")
        return None

    # AUTO-FILL LEVERAGE FROM OPEN SMART DCA - BEFORE DCA OPENS
    if AUTO_LEVERAGE:
        leverage_to_use = auto_fill_leverage_from_dca(signal)
    else:
        leverage_to_use = DEFAULT_LEVERAGE

    try:
        exchange.set_leverage(leverage_to_use, signal['pair'])
        print(f"✅ Leverage Auto-Filled to {leverage_to_use}x for {signal['pair']}")
    except Exception as e:
        print(f"Leverage set failed: {e}")

    # Smart DCA - 3 SHORT orders with auto leverage already set
    dca_levels = smart_dca_entries(signal['entry'], amount_usdt)
    print(f"Smart DCA: {dca_levels} | Leverage: {leverage_to_use}x")
    for level in dca_levels:
        qty = level['amount_usdt'] / level['price']
        try:
            exchange.create_limit_order(signal['pair'], 'sell', qty, level['price'])
            print(f"✅ DCA SHORT: {qty} @ {level['price']} | Lev {leverage_to_use}x")
        except Exception as e:
            print(f"DCA failed: {e}")

    # TP + SL - For SHORT: TP below, SL above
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
        except: pass
        return None
    return True

def auto_transfer_to_spot():
    # If balance > 100 USDT, transfer excess to Spot
    balance = get_futures_balance()
    if balance > AUTO_TRANSFER_LIMIT:
        excess = balance - AUTO_TRANSFER_LIMIT
        print(f"💰 Balance {balance} > 100 USDT. Transferring {excess} USDT to Spot...")
        try:
            exchange.transfer('USDT', excess, 'future', 'spot')
            print(f"✅ Transferred {excess} USDT to Spot")
        except Exception as e:
            print(f"Transfer failed: {e}")

def main_loop():
    print(f"🤖 {BOT_NAME} Started - SHORT ONLY - 24/7 - Smart DCA 15% - AUTO Leverage MAX 10x")
    while True:
        try:
            signals = get_signals()
            for sig in signals:
                if is_signal_valid(sig):
                    positions = exchange.fetch_positions([sig['pair']])
                    has_open = any(float(p.get('contracts', 0)) > 0 for p in positions)
                    if has_open:
                        print(f"⏳ Already in {sig['pair']}, waiting for TP/SL...")
                        continue
                    open_short_with_tp_sl(sig)
                    # After TP/SL hit, Binance closes it, next loop picks new signal
            auto_transfer_to_spot()
            print("Sleeping 60s... Bot working 24/7")
            time.sleep(60)
        except Exception as e:
            print(f"Loop error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main_loop()
