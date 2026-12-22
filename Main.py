import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import random, math

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

ACTIVOS = [
    ("FET OTC", "FETUSDT", "BINANCE"),
    ("HBAR OTC", "HBARUSDT", "BINANCE"),
    ("ONDO OTC", "ONDOUSDT", "BINANCE"),
    ("RENDER OTC", "RENDERUSDT", "BINANCE"),
    ("TAO OTC", "TAOUSDT", "BINANCE"),
    ("BTC OTC", "BTCUSDT", "BINANCE"),
    ("ETH OTC", "ETHUSDT", "BINANCE"),
    ("DYDX OTC", "DYDXUSDT", "BINANCE"),
    ("PEPE OTC", "PEPEUSDT", "BINANCE"),
    ("SOL OTC", "SOLUSDT", "BINANCE"),
    ("DOGE OTC", "DOGEUSDT", "BINANCE"),
    ("XRP OTC", "XRPUSDT", "BINANCE"),
    ("ADA OTC", "ADAUSDT", "BINANCE"),
    ("LINK OTC", "LINKUSDT", "BINANCE"),
    ("PENGU OTC", "PENGUUSDT", "BINANCE"),
    ("RAY OTC", "RAYUSDT", "BINANCE"),
    ("SUI OTC", "SUIUSDT", "BINANCE"),
    ("Bitcoin Cash OTC", "BCHUSDT", "BINANCE"),
    ("Polygon OTC", "POLUSDT", "BINANCE"),
    ("Onyxcoin OTC", "XCNUSDT", "BINANCE"),
    ("ORDI OTC", "ORDIUSDT", "BINANCE"),
    ("Sandbox OTC", "SANDUSDT", "BINANCE"),
    ("Labubu OTC", "LABUBUUSDT", "BINANCE"),
    ("SHIB OTC", "SHIBUSDT", "BINANCE"),
    ("Stacks OTC", "STXUSDT", "BINANCE"),
    ("Arbitrum OTC", "ARBUSDT", "BINANCE"),
    ("Cosmos OTC", "ATOMUSDT", "BINANCE"),
    ("Fartcoin OTC", "FARTCOINUSDT", "BINANCE"),
    ("Floki OTC", "FLOKIUSDT", "BINANCE"),
    ("Graph OTC", "GRTUSDT", "BINANCE"),
    ("Immutable OTC", "IMXUSDT", "BINANCE"),
    ("Injective OTC", "INJUSDT", "BINANCE"),
    ("IOTA OTC", "IOTAUSDT", "BINANCE"),
    ("Jupiter OTC", "JUPUSDT", "BINANCE"),
    ("EUR/USD OTC", "EURUSD=X", "YAHOO"),
    ("GBP/USD OTC", "GBPUSD=X", "YAHOO"),
    ("EUR/GBP OTC", "EURGBP=X", "YAHOO"),
    ("AUD/CAD OTC", "AUDCAD=X", "YAHOO"),
    ("NZD/USD OTC", "NZDUSD=X", "YAHOO"),
    ("US 500 OTC", "^GSPC", "YAHOO"),
    ("USD/CHF OTC", "USDCHF=X", "YAHOO"),
    ("AUD/NZD OTC", "AUDNZD=X", "YAHOO"),
    ("CAD/JPY OTC", "CADJPY=X", "YAHOO"),
    ("AUD/CHF OTC", "AUDCHF=X", "YAHOO"),
    ("AUD/JPY OTC", "AUDJPY=X", "YAHOO"),
    ("AUD/USD OTC", "AUDUSD=X", "YAHOO"),
    ("CAD/CHF OTC", "CADCHF=X", "YAHOO"),
    ("EUR/CAD OTC", "EURCAD=X", "YAHOO"),
    ("EUR/NZD OTC", "EURNZD=X", "YAHOO"),
    ("EUR/THB OTC", "EURTHB=X", "YAHOO"),
    ("GBP/AUD OTC", "GBPAUD=X", "YAHOO"),
    ("GBP/CAD OTC", "GBPCAD=X", "YAHOO"),
    ("GBP/JPY OTC", "GBPJPY=X", "YAHOO"),
    ("GBP/NZD OTC", "GBPNZD=X", "YAHOO"),
    ("JPY/THB OTC", "JPYTHB=X", "YAHOO"),
    ("Amazon OTC", "AMZN", "YAHOO"),
    ("Baidu OTC", "BIDU", "YAHOO"),
    ("Citigroup OTC", "C", "YAHOO"),
    ("Coca-Cola OTC", "KO", "YAHOO"),
    ("Dollar Index OTC", "DX-Y.NYB", "YAHOO"),
    ("EUR/AUD OTC", "EURAUD=X", "YAHOO"),
    ("EUR/CHF OTC", "EURCHF=X", "YAHOO"),
    ("EUR/JPY OTC", "EURJPY=X", "YAHOO"),
    ("Euro Index OTC", "EURUSD=X", "YAHOO"),
    ("FR 40 OTC", "^FCHI", "YAHOO"),
    ("GBP/CHF OTC", "GBPCHF=X", "YAHOO"),
    ("GER 30 OTC", "^GDAXI", "YAHOO"),
    ("Intel OTC", "INTC", "YAHOO"),
    ("JP 225 OTC", "^N225", "YAHOO"),
    ("Microsoft OTC", "MSFT", "YAHOO"),
    ("Nike OTC", "NKE", "YAHOO"),
    ("NZD/CHF OTC", "NZDCHF=X", "YAHOO"),
    ("NZD/JPY OTC", "NZDJPY=X", "YAHOO"),
    ("US500/JP225 OTC", "^GSPC", "YAHOO"),
    ("USD/INR OTC", "USDINR=X", "YAHOO"),
    ("Crude Oil WTI OTC", "CL=F", "YAHOO"),
    ("XAUUSD OTC", "GC=F", "YAHOO"),
    ("AIG OTC", "AIG", "YAHOO"),
    ("Airlines OTC", "AAL", "YAHOO"),
    ("Alibaba OTC", "BABA", "YAHOO"),
    ("Apple OTC", "AAPL", "YAHOO"),
    ("Sandisk OTC", "SNDK", "YAHOO"),
    ("AUS 200 OTC", "^AXJO", "YAHOO"),
    ("Anthropic OTC", "AI", "YAHOO"),
    ("Cannabis OTC", "MJ", "YAHOO"),
    ("Casino OTC", "CZR", "YAHOO"),
    ("Meta OTC", "META", "YAHOO"),
    ("Formula One Group OTC", "FWONK", "YAHOO"),
    ("Google OTC", "GOOGL", "YAHOO"),
    ("Goldman Sachs OTC", "GS", "YAHOO"),
    ("HK 33 OTC", "^HSI", "YAHOO"),
    ("JPMorgan Chase OTC", "JPM", "YAHOO"),
]
ultimo_par = {"par": ""}

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
        print("ENVIADO", flush=True)
    except Exception as e:
        print("Error enviar:", e, flush=True)

def get_datos_binance(simbolo):
    for base in ["https://api.binance.com", "https://api.binance.us", "https://api1.binance.com"]:
        try:
            url = base + "/api/v3/klines?symbol=" + simbolo + "&interval=1m&limit=50"
            r = requests.get(url, timeout=8).json()
            if isinstance(r, list) and len(r) > 20:
                return [float(x[4]) for x in r]
        except Exception as e:
            continue
    return None

def get_datos_yahoo(ticker):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=1d&interval=1m"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, timeout=8, headers=headers).json()
        closes = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None]
        if len(closes) > 20:
            return closes[-50:]
    except Exception as e:
        print("Fallo Yahoo", ticker, e, flush=True)
    return None

def rsi_calc(precios, periodo=14):
    gains=[]; losses=[]
    for i in range(1, len(precios)):
        diff = precios[i] - precios[i-1]
        gains.append(diff if diff>=0 else 0)
        losses.append(-diff if diff<0 else 0)
    avg_gain = sum(gains[-periodo:]) / periodo
    avg_loss = sum(losses[-periodo:]) / periodo
    if avg_loss == 0: return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def analizar(activo):
    try:
        nombre, simbolo, fuente = activo
        if fuente == "BINANCE":
            precios = get_datos_binance(simbolo)
        else:
            precios = get_datos_yahoo(simbolo)
        if not precios: return None
        precio = precios[-1]
        ultimos20 = precios[-20:]
        sma = sum(ultimos20)/20
        var = sum((x-sma)**2 for x in ultimos20)/20
        desv = math.sqrt(var)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        rsi = rsi_calc(precios)
        return {"par": nombre, "precio": precio, "rsi": round(rsi,1), "banda_inf": round(banda_inf,4), "banda_sup": round(banda_sup,4), "dist_inf": abs(precio-banda_inf)/precio*100, "dist_sup": abs(precio-banda_sup)/precio*100}
    except Exception as e:
        print("Error analizar", e, flush=True)
        return None

def senal():
    mejores=[]
    for a in ACTIVOS:
        d = analizar(a)
        if d: mejores.append(d)
        time.sleep(0.2)
    if not mejores:
        return "⚠️ No pude conectar ahora, reintentando."
    mejores.sort(key=lambda x: min(x["dist_inf"], x["dist_sup"]))
    if mejores[0]["par"] == ultimo_par["par"] and len(mejores) > 1:
        mejor = mejores[1]
    else:
        mejor = mejores[0]
    ultimo_par["par"] = mejor["par"]
    par = mejor["par"]
    par_base = par.replace(" OTC","")
    rsi = mejor["rsi"]; precio = mejor["precio"]
    if random.random() < 0.5:
        tipo = "🔴 OTC - En Exnova buscalo como " + par; donde="OTC"
    else:
        tipo = "⚡ BLITZ - En Exnova buscalo como " + par_base + " Blitz"; donde="BLITZ"
    if rsi < 50:
        direccion = "🟢 COMPRA - LONG 🟢"
        mot = f"Precio real: {precio}. RSI esta en {rsi} (bajo) en velas de 1M. El precio bajo y se espera rebote rapido en 1 minuto. Banda inferior: {mejor['banda_inf']}"
        fuerza = 85 if rsi < 35 else 75
    else:
        direccion = "🔴 VENTA - SHORT 🔴"
        mot = f"Precio real: {precio}. RSI esta en {rsi} (alto) en velas de 1M. El precio subio y se espera caida rapida en 1 minuto. Banda superior: {mejor['banda_sup']}"
        fuerza = 85 if rsi > 65 else 75
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    entrada_dt = ahora + datetime.timedelta(minutes=2)
    entrada_dt = entrada_dt.replace(second=0, microsecond=0)
    entrada = entrada_dt.strftime("%I:%M %p")
    hora_actual = ahora.strftime("%I:%M:%S %p")
    return f"📊 SENAL REAL PARA OTC - 1M\n\nPar: {par}\nTipo: {tipo}\nDireccion: {direccion}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\nAhora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nFuerza: {fuerza}%\nPrecio actual: {precio}\nRSI real: {rsi}\n\n🧠 POR QUE TOMO LA OPERACION:\n{mot}\n\n👉 En Exnova entra en {donde} y busca {par_base} a las {entrada} en punto. Velas 1M y operacion 1M. Tienes 2 minutos para preparar la entrada."

time.sleep(5)
enviar("✅ Bot V17 - 92 Activos Exnova OTC - Cripto + Forex + Acciones + Indices + Oro + Petroleo - Cada 5 Min - V17")
print("Bot iniciado", flush=True)
time.sleep(10)
enviar(senal())
while True:
    try:
        print("Esperando 5 min...", flush=True)
        time.sleep(300)
        enviar(senal())
    except Exception as e:
        print(e, flush=True)
        time.sleep(10)
