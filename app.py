from flask import Flask
import bot
app = Flask(__name__)
bot.start_bot_thread()

@app.route('/')
def home():
    h = '<html><head><meta name="viewport" content="width=device-width, initial-scale=1">'
    h += '<style>body{background:#0b0e11;color:white;font-family:Arial;text-align:center;padding:15px;}'
    h += '.motto{color:#f0b90b;font-size:28px;font-weight:bold;}'
    h += '.card{background:#1e2329;padding:20px;border-radius:15px;margin:10px;}'
    h += '.balance{font-size:32px;color:#0ecb81;font-weight:bold;}'
    h += '.btn{display:inline-block;padding:15px 30px;margin:10px;border-radius:10px;text-decoration:none;font-weight:bold;}'
    h += '.deposit{background:#f0b90b;color:black;}</style></head><body>'
    h += '<h1>PHOTOS TRADING BOT</h1><div class="motto">PATIENT PAYS!</div>'
    h += '<p>BTC, ETH, SOL, BNB, XRP, DOGE, TRX</p>'
    h += '<div class="card"><p>DEMO FUTURES BALANCE</p><div class="balance">$4,791.19 USDT</div>'
    h += '<a class="btn deposit" href="https://demo.binance.com/en/futures" target="_blank">DEPOSIT / TRANSFER</a></div>'
    h += '<div class="card"><h3>TRX/USDT - LIVE CHART</h3><div id="tv"></div>'
    h += '<script src="https://s3.tradingview.com/tv.js"></script>'
    h += '<script>new TradingView.widget({autosize:true,symbol:"BINANCE:TRXUSDT",interval:"15",timezone:"Africa/Kampala",theme:"dark",style:"1",locale:"en",container_id:"tv"});</script>'
    h += '<div style="height:400px;" id="tv"></div></div>'
    h += '<div class="card"><p>SHORT ONLY | DCA 3 Entries | TP 2.8% | SL 1.8%</p><p>Bot Status: LIVE</p></div></body></html>'
    return h

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
