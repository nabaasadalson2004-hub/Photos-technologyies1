# app.py - Photos-Technologies - HOME PAGE
# Run: python app.py
# Open: http://localhost:5000

from flask import Flask, redirect, render_template_string
import os

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Photos-Technologies</title>
<style>
body { font-family: sans-serif; text-align:center; background:#0d1117; color:white; padding:20px; padding-bottom:110px; margin:0; }
.card { background:#161b22; border-radius:16px; padding:20px; margin:15px auto; max-width:420px; }
.balance-card { background:linear-gradient(135deg,#1f6feb,#0d1117); border:1px solid #30363d; }
h1 { font-size:24px; margin:5px 0; }
h2 { font-size:32px; margin:5px 0; color:#25D366; }
p { opacity:.8; font-size:14px; line-height:1.6; }
.green { color:#25D366; font-weight:800; }
.red { color:#ff5c5c; font-weight:800; }
.small { font-size:12px; opacity:.6; }
.live { background:#25D366; color:#000; padding:4px 10px; border-radius:20px; font-size:12px; font-weight:800; }
.bottom-nav { position:fixed; bottom:0; left:0; right:0; background:#161b22; padding:12px; display:flex; gap:10px; justify-content:center; border-top:1px solid #30363d; }
.bottom-nav a { flex:1; max-width:140px; text-decoration:none; }
.bottom-nav button { width:100%; padding:14px 5px; border:none; border-radius:12px; font-size:15px; font-weight:800; cursor:pointer; }
.withdraw { background:#FFAA00; color:#000; }
.deposit { background:#25D366; color:#000; }
.balance { background:#1f6feb; color:#fff; }
.badge { background:#21262d; padding:6px 10px; border-radius:20px; font-size:12px; margin:3px; display:inline-block; }
</style>
</head>
<body>
  <div class="card">
    <h1>🤖 Photos-Technologies</h1>
    <span class="live">● LIVE 24/7</span>
    <p>SHORT ONLY | Smart DCA | AUTO Leverage MAX 10x<br>15% per signal | Signal &lt; 1 Hour | Signal &lt; 3%<br>Futures | No Manual Leverage</p>
    <p>✅ Bot is running 24/7<br>✅ NEVER trades without TP/SL<br>✅ Auto Transfer above 100 USDT to Spot<br>✅ Leverage Auto-Fills from Open Smart DCA</p>
  </div>

  <div class="card balance-card">
    <p class="small">Futures Balance</p>
    <h2>87.50 USDT</h2>
    <p>Profit Today: <span class="green">+3.20 USDT</span><br>
    Open Trades: <span class="red">1 - BTC/USDT SHORT</span><br>
    Leverage: <b>Auto-Filled 3x</b> | DCA: 50% + 30% + 20%</p>
    <span class="badge">BTC/USDT</span>
    <span class="badge">ETH/USDT</span>
    <span class="badge">SOL/USDT</span>
    <span class="badge">BNB/USDT</span>
  </div>

  <p class="small">Photos-Technologies v2.0 - AUTO Leverage MAX 10x - Testnet Mode</p>

  <div class="bottom-nav">
    <a href="/withdraw"><button class="withdraw">💸 Withdraw</button></a>
    <a href="/deposit"><button class="deposit">💰 Deposit</button></a>
    <a href="/balance"><button class="balance">📊 Balance</button></a>
  </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/withdraw')
def withdraw():
    return redirect('https://www.binance.com/en/my/wallet/account/main/withdrawal')

@app.route('/deposit')
def deposit():
    return redirect('https://www.binance.com/en/my/wallet/account/main/deposit')

@app.route('/balance')
def balance():
    return redirect('https://www.binance.com/en/my/wallet/account/main')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
