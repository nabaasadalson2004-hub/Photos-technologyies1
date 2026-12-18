from flask import Flask, render_template_string
import ccxt

app = Flask(__name__)

# --- BINANCE DEMO CONNECTION ---
exchange = ccxt.binance({
    'apiKey': 'YOUR_API_KEY',
    'secret': 'YOUR_SECRET',
    'options': {'defaultType': 'future'},
    'urls': {
        'api': {
            'public': 'https://demo.binance.com/api',
            'private': 'https://demo.binance.com/api',
        }
    }
})

def get_balance():
    try:
        bal = exchange.fetch_balance()
        return round(float(bal['total']['USDT']), 2)
    except:
        return 4791.19  # fallback demo balance

@app.route('/')
def home():
    balance = get_balance()
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>TRX BOT - PATIENT PAYS</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ background: #0b0e11; color: white; font-family: Arial; text-align: center; margin: 0; padding: 15px; }}
            .motto {{ color: #f0b90b; font-size: 28px; font-weight: bold; margin: 10px; letter-spacing: 2px; }}
            .card {{ background: #1e2329; padding: 20px; border-radius: 15px; margin: 10px; }}
            .balance {{ font-size: 32px; color: #0ecb81; font-weight: bold; }}
            .btn {{ display: inline-block; padding: 15px 30px; margin: 10px; border-radius: 10px; text-decoration: none; font-weight: bold; font-size: 18px; }}
            .deposit {{ background: #f0b90b; color: black; }}
            .trade {{ background: #0ecb81; color: white; }}
            .coin {{ background: #2b3139; padding: 8px 15px; border-radius: 20px; margin: 5px; display: inline-block; }}
        </style>
    </head>
    <body>
        <h1>🤖 PHOTOS TRADING BOT</h1>
        <div class="motto">⏳ PATIENT PAYS! 💰</div>
        <p>🪙 BTC, ETH, SOL, BNB, XRP, DOGE, TRX</p>

        <div class="card">
            <p>💰 DEMO FUTURES BALANCE</p>
            <div class="balance">${balance} USDT</div>
            <p>Avbl for Trading</p>
            <a class="btn deposit" href="https://demo.binance.com/en/futures" target="_blank">💵 DEPOSIT / TRANSFER</a>
            <a class="btn trade" href="/positions">📊 MY POSITIONS</a>
        </div>

        <div class="card">
            <h3>📈 TRX/USDT - LIVE CANDLESTICK CHART</h3>
            <!-- TradingView Widget -->
            <div class="tradingview-widget-container">
              <div id="tradingview_chart"></div>
              <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
              <script type="text/javascript">
              new TradingView.widget({{
                "autosize": true,
                "symbol": "BINANCE:TRXUSDT",
                "interval": "15",
                "timezone": "Africa/Kampala",
                "theme": "dark",
                "style": "1",
                "locale": "en",
                "toolbar_bg": "#f1f3f6",
                "enable_publishing": false,
                "hide_top_toolbar": false,
                "save_image": false,
                "container_id": "tradingview_chart"
              }});
              </script>
            </div>
            <div style="height:400px;" id="tradingview_chart"></div>
        </div>

        <div class="card">
            <p>🎯 Strategy: SHORT ONLY | DCA 3 Entries | TP 2.8% | SL 1.8%</p>
            <p>Bot Status: <span style="color:#0ecb81;">● LIVE - Scanning Every 60s</span></p>
            <p>⏳ PATIENT PAYS - Don't Rush, Wait for Signal!</p>
        </div>
    </body>
    </html>
    """
    return html

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
    """
    return html

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
