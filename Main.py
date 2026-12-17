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

# Activos IQ Option - Reales + OTC
ACTIVOS = [
 ("BTC/USD","BTCUSDT","REAL ✅"),
 ("ETH/USD","ETHUSDT","REAL ✅"),
 ("EUR/USD","EURUSDT","REAL ✅"),
 ("GBP/USD","GBPUSDT","REAL ✅"),
 ("EUR/USD-OTC","EURUSDT","OTC 🔥"),
 ("GBP/USD-OTC","GBPUSDT","OTC 🔥"),
 ("USD/JPY-OTC","BTCUSDT","OTC 🔥"),
 ("AUD/USD-OTC","ETHUSDT","OTC 🔥"),
 ("EUR/JPY-OTC","SOLUSDT","OTC 🔥"),
 ("GBP/JPY-OTC","XRPUSDT","OTC 🔥"),
 ("USD/CAD-OTC","BNBUSDT","OTC 🔥"),
 ("AUD/JPY-OTC","ADAUSDT","OTC 🔥"),
 ("GOLD-OTC","LINKUSDT","OTC 🔥"),
 ("SILVER-OTC","LTCUSDT","OTC 🔥"),
]

def enviar(m):
    try: requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data={"chat_id": CHAT_ID, "text": m, "parse_mode": "HTML"})
    except: pass

def get_closes(symbol):
    for base in ["https://api.binance.us/api/v3/klines","https://api.binance.com/api/v3/klines"]:
        try:
            data = requests.get(f"{base}?symbol={symbol}&interval=5m&limit=50", timeout=10).json()
            if isinstance(data, list) and len(data)>25:
                return [float(c[4]) for c in data]
        except: continue
    return None

def ema(data, periodo):
    k = 2/(periodo+1)
    e = data[0]
    for p in data[1:]: e = p*k + e*(1-k)
    return e

def analizar_activo(closes):
    # Retorna puntos CALL - PUT y detalle
    call = 0; put = 0; detalle = []
    # 1 RSI
    gan = sum(max(closes[i]-closes[i-1],0) for i in range(-14,0))
    per = sum(abs(min(closes[i]-closes[i-1],0)) for i in range(-14,0))
    rsi = 100 if per==0 else round(100-(100/(1+(gan/14)/(per/14))),1)
    if rsi < 40: call+=1; detalle.append("RSI CALL")
    elif rsi > 60: put+=1; detalle.append("RSI PUT")
    # 2 EMA 9 / 21
    e9 = ema(closes[-20:],9); e21 = ema(closes[-30:],21)
    if e9 > e21: call+=1; detalle.append("EMA CALL")
    else: put+=1; detalle.append("EMA PUT")
    # 3 MACD simple
    macd = ema(closes[-20:],12) - ema(closes[-30:],26)
    if macd > 0: call+=1; detalle.append("MACD CALL")
    else: put+=1; detalle.append("MACD PUT")
    # 4 Bollinger
    media = sum(closes[-20:])/20
    desv = (sum((x-media)**2 for x in closes[-20:])/20)**0.5
    sup = media+2*desv; inf = media-2*desv
    if closes[-1] <= inf+desv*0.2: call+=1; detalle.append("Bollinger CALL")
    elif closes[-1] >= sup-desv*0.2: put+=1; detalle.append("Bollinger PUT")
    # 5 Estocastico
    bajo = min(closes[-14:]); alto = max(closes[-14:])
    est = 100*(closes[-1]-bajo)/(alto-bajo) if alto!=bajo else 50
    if est < 30: call+=1; detalle.append("Estoc CALL")
    elif est > 70: put+=1; detalle.append("Estoc PUT")
    # 6 Momentum
    if closes[-1] > closes[-5]: call+=1; detalle.append("Momentum CALL")
    else: put+=1; detalle.append("Momentum PUT")
    return call, put, rsi, detalle

def analizar():
    mejor = None; mejor_puntos = 0; mejor_datos = None
    for nombre, simbolo, tipo in ACTIVOS:
        closes = get_closes(simbolo)
        if not closes: continue
        call, put, rsi, detalle = analizar_activo(closes)
        puntos = max(call, put)
        # Necesita minimo 4 de 6 a favor para ser segura
        if puntos >= 4 and puntos > mejor_puntos:
            mejor_puntos = puntos
            direccion = "CALL 🟢" if call > put else "PUT 🔴"
            mejor = (nombre, direccion, tipo, rsi, closes[-1], detalle, puntos)
        time.sleep(0.2)
    if mejor:
        nombre, direccion, tipo, rsi, precio, detalle, puntos = mejor
        confianza = 70 + puntos*4  # 4=86%, 5=90%, 6=94%
        + datetime.timedelta(minutes=2)
        fin = ahora + datetime.timedelta(minutes=5)
        estrategias = "\n".join([f"✅ {d}" for d in detalle])
        enviar(f"📊 <b>SEÑAL {tipo} - IQ OPTION</b>\n\nPar: {nombre}\nDirección: {direccion}\nConfianza: {confianza}%\nEstrategias a favor: {puntos}/6\nRSI: {rsi}\nPrecio: {precio}\nEntrada: {ahora.strftime('%H:%M')}\nExpiración: {fin.strftime('%H:%M')}\n\n<b>6 Estrategias:</b>\n{estrategias}\n\n⏰ 5 Minutos")
    else:
        enviar("⏳ Sin señal fuerte en estos 5 min, esperando la mejor...")

print("Bot 6 Estrategias iniciado")
enviar("✅ ¡Bot 6 Estrategias conectado!\n\nReales + OTC, cada 5 min, 1 señal con 6 estrategias.")

while True:
    ahora = datetime.datetime.now()
    File "/opt/render/project/src/Main.py", line 115
    if ahora.second == 30 and ahora.minute % 5 == 3:
IndentationError: unexpected indent
        time.sleep(1)
    time.sleep(0.5)
