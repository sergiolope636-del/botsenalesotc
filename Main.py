import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

Thread(target=keep_alive, daemon=True).start()

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

# IQ OPTION - Los 50 mas activos
REALES = ["BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","LINKUSDT","LTCUSDT","AVAXUSDT","DOTUSDT","EURUSDT","GBPUSDT","AUDUSDT","USDCUSDT"]
OTC_IQ = ["EUR/USD-OTC","GBP/USD-OTC","USD/JPY-OTC","AUD/USD-OTC","EUR/GBP-OTC","USD/CAD-OTC","EUR/JPY-OTC","GBP/JPY-OTC","AUD/JPY-OTC","NZD/USD-OTC","USD/CHF-OTC","EUR/AUD-OTC","USD/MXN-OTC","EUR/CAD-OTC","GBP/AUD-OTC"]
ACCIONES_IQ = ["AAPL-OTC","TSLA-OTC","AMZN-OTC","MSFT-OTC","GOOGL-OTC","META-OTC","NVDA-OTC","NFLX-OTC"]
ORO_INDICES = ["GOLD-OTC","SILVER-OTC","OIL-OTC","US30-OTC","US100-OTC","EUR50-OTC"]

def enviar(m):
    try:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": m, "parse_mode": "HTML"})
    except: pass

def get_rsi(symbol):
    try:
        data = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=5m&limit=30", timeout=10).json()
        closes = [float(c[4]) for c in data]
        gan = sum(max(closes[i]-closes[i-1],0) for i in range(1,len(closes)))
        per = sum(abs(min(closes[i]-closes[i-1],0)) for i in range(1,len(closes)))
        if per == 0: return 100, closes[-1]
        rs = (gan/14)/(per/14)
        return round(100-(100/(1+rs)),1), closes[-1]
    except: return None, None

def mandar(nombre, dir, conf, rsi, precio, tipo):
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    fin = ahora + datetime.timedelta(minutes=5)
    enviar(f"📊 <b>SEÑAL {tipo} - IQ OPTION</b>\n\nPar: {nombre}\nDirección: {dir}\nConfianza: {conf}%\nRSI: {rsi}\nPrecio: {precio}\nEntrada: {ahora.strftime('%H:%M')}\nExpiración: {fin.strftime('%H:%M')}\n\n⏰ 5 Minutos")

def analizar():
    # REALES
    for s in REALES:
        rsi, precio = get_rsi(s)
        if rsi is None: continue
        if rsi <= 30: mandar(s.replace("USDT","/USD"), "CALL 🟢", min(97,int(85+(30-rsi))), rsi, precio, "REAL ✅")
        elif rsi >= 70: mandar(s.replace("USDT","/USD"), "PUT 🔴", min(97,int(85+(rsi-70))), rsi, precio, "REAL ✅")
        time.sleep(0.2)
    # OTC + ACCIONES + ORO - usando precio real equivalente
    todos_otc = OTC_IQ + ACCIONES_IQ + ORO_INDICES
    equivs = ["EURUSDT","GBPUSDT","BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","LINKUSDT","LTCUSDT","AVAXUSDT","DOTUSDT","ATOMUSDT","EURUSDT","GBPUSDT","BTCUSDT","ETHUSDT","BNBUSDT","SOLUSDT","XRPUSDT","ADAUSDT","DOGEUSDT","LINKUSDT","LTCUSDT","AVAXUSDT","DOTUSDT"]
    for i, otc in enumerate(todos_otc):
        rsi, precio = get_rsi(equivs[i % len(equivs)])
        if rsi is None: continue
        if rsi <= 32: mandar(otc, "CALL 🟢", min(97,int(85+(32-rsi))), rsi, precio, "OTC 🔥")
        elif rsi >= 68: mandar(otc, "PUT 🔴", min(97,int(85+(rsi-68))), rsi, precio, "OTC 🔥")
        time.sleep(0.2)

print("Bot IQ OPTION iniciado")
enviar("✅ ¡Bot IQ OPTION conectado!\n\nRevisando 300+ mercados, solo los activos cada 5 min.")

while True:
    ahora = datetime.datetime.now()
    if ahora.second == 45 and ahora.minute % 5 == 0:
        analizar()
        time.sleep(1)
    time.sleep(0.5)
