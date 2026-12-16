@app.route('/')
def home():
    bal = get_futures_balance()
    return f"""
    <html>
    <head><title>Photos-Technologies</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {{ background: #0b0e11; color: white; font-family: Arial; text-align: center; padding: 15px; }}
        .card {{ background: #1e2329; padding: 20px; border-radius: 15px; margin: 10px 0; }}
        .bal {{ font-size: 32px; color: #f0b90b; font-weight: bold; }}
        .motto {{ font-size: 22px; color: #2ebd85; font-weight: bold; letter-spacing: 2px; }}
        .btn {{ display: block; background: #f0b90b; color: black; padding: 15px; margin: 10px 0; border-radius: 10px; text-decoration: none; font-weight: bold; font-size: 18px; }}
        .btn2 {{ background: #2ebd85; }}
    </style>
    </head>
    <body>
        <h1>🤖 Photos-Technologies</h1>
        <p class="motto">"PATIENT PAYS"</p>

        <div class="card">
            <p>💰 DEMO BALANCE</p>
            <p class="bal">{bal:.2f} USDT</p>
            <p>📊 Trades Today: {trades_today} / 6</p>
            <p>🪙 BTC, ETH, SOL, BNB, XRP, DOGE</p>
            <p>🎯 SHORT ONLY | TP <3% | 2hrs Cooldown</p>
            <p>✅ LIVE - Scanning Every 60s</p>
        </div>

        <a class="btn" href="https://www.binance.com/en/futures/testnet" target="_blank">💰 DEPOSIT / TOP UP DEMO</a>
        <a class="btn btn2" href="/">🔄 REFRESH BALANCE</a>

        <div class="card">
            <h3>📈 LIVE CHART - BTC/USDT</h3>
            <!-- TradingView Widget -->
            <div class="tradingview-widget-container">
              <div id="tradingview_btc"></div>
              <script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script>
              <script type="text/javascript">
              new TradingView.widget({{
                "width": "100%",
                "height": 400,
                "symbol": "BINANCE:BTCUSDT",
                "interval": "15",
                "timezone": "Africa/Kampala",
                "theme": "dark",
                "style": "1",
                "locale": "en",
                "toolbar_bg": "#f1f3f6",
                "enable_publishing": false,
                "hide_top_toolbar": false,
                "save_image": false,
                "container_id": "tradingview_btc"
              }});
              </script>
            </div>
        </div>

        <p>Last Trades: {last_trade_time}</p>
        <p style="color:#888;">Photos-Technologies | Patient Pays</p>
    </body>
    </html>
    """
