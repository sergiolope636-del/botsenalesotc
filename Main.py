import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import math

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
    ("FET OTC", "FETUSDT", "BINANCE"), ("HBAR OTC", "HBARUSDT", "BINANCE"),
    ("ONDO OTC", "ONDOUSDT", "BINANCE"), ("RENDER OTC", "RENDERUSDT", "BINANCE"),
    ("TAO OTC", "TAOUSDT", "BINANCE"), ("BTC OTC", "BTCUSDT", "BINANCE"),
    ("ETH OTC", "ETHUSDT", "BINANCE"), ("DYDX OTC", "DYDXUSDT", "BINANCE"),
    ("PEPE OTC", "PEPEUSDT", "BINANCE"), ("SOL OTC", "SOLUSDT", "BINANCE"),
    ("DOGE OTC", "DOGEUSDT", "BINANCE"), ("XRP OTC", "XRPUSDT", "BINANCE"),
    ("ADA OTC", "ADAUSDT", "BINANCE"), ("LINK OTC", "LINKUSDT", "BINANCE"),
    ("PENGU OTC", "PENGUUSDT", "BINANCE"), ("RAY OTC", "RAYUSDT", "BINANCE"),
    ("SUI OTC", "SUIUSDT", "BINANCE"), ("Bitcoin Cash OTC", "BCHUSDT", "BINANCE"),
    ("Polygon OTC", "POLUSDT", "BINANCE"), ("Onyxcoin OTC", "XCNUSDT", "BINANCE"),
    ("ORDI OTC", "ORDIUSDT", "BINANCE"), ("Sandbox OTC", "SANDUSDT", "BINANCE"),
    ("Labubu OTC", "LABUBUUSDT", "BINANCE"), ("SHIB OTC", "SHIBUSDT", "BINANCE"),
    ("Stacks OTC", "STXUSDT", "BINANCE"), ("Arbitrum OTC", "ARBUSDT", "BINANCE"),
    ("Cosmos OTC", "ATOMUSDT", "BINANCE"), ("Fartcoin OTC", "FARTCOINUSDT", "BINANCE"),
    ("Floki OTC", "FLOKIUSDT", "BINANCE"), ("Graph OTC", "GRTUSDT", "BINANCE"),
    ("Immutable OTC", "IMXUSDT", "BINANCE"), ("Injective OTC", "INJUSDT", "BINANCE"),
    ("IOTA OTC", "IOTAUSDT", "BINANCE"), ("Jupiter OTC", "JUPUSDT", "BINANCE"),
    ("EUR/USD OTC", "EURUSD=X", "YAHOO"), ("GBP/USD OTC", "GBPUSD=X", "YAHOO"),
    ("EUR/GBP OTC", "EURGBP=X", "YAHOO"), ("AUD/CAD OTC", "AUDCAD=X", "YAHOO"),
    ("NZD/USD OTC", "NZDUSD=X", "YAHOO"), ("US 500 OTC", "^GSPC", "YAHOO"),
    ("USD/CHF OTC", "USDCHF=X", "YAHOO"), ("AUD/NZD OTC", "AUDNZD=X", "YAHOO"),
    ("CAD/JPY OTC", "CADJPY=X", "YAHOO"), ("AUD/CHF OTC", "AUDCHF=X", "YAHOO"),
    ("AUD/JPY OTC", "AUDJPY=X", "YAHOO"), ("AUD/USD OTC", "AUDUSD=X", "YAHOO"),
    ("CAD/CHF OTC", "CADCHF=X", "YAHOO"), ("EUR/CAD OTC", "EURCAD=X", "YAHOO"),
    ("EUR/NZD OTC", "EURNZD=X", "YAHOO"), ("EUR/THB OTC", "EURTHB=X", "YAHOO"),
    ("GBP/AUD OTC", "GBPAUD=X", "YAHOO"), ("GBP/CAD OTC", "GBPCAD=X", "YAHOO"),
    ("GBP/JPY OTC", "GBPJPY=X", "YAHOO"), ("GBP/NZD OTC", "GBPNZD=X", "YAHOO"),
    ("JPY/THB OTC", "JPYTHB=X", "YAHOO"), ("Amazon OTC", "AMZN", "YAHOO"),
    ("Baidu OTC", "BIDU", "YAHOO"), ("Citigroup OTC", "C", "YAHOO"),
    ("Coca-Cola OTC", "KO", "YAHOO"), ("Dollar Index OTC", "DX-Y.NYB", "YAHOO"),
    ("EUR/AUD OTC", "EURAUD=X", "YAHOO"), ("EUR/CHF OTC", "EURCHF=X", "YAHOO"),
    ("EUR/JPY OTC", "EURJPY=X", "YAHOO"), ("Euro Index OTC", "EURUSD=X", "YAHOO"),
    ("FR 40 OTC", "^FCHI", "YAHOO"), ("GBP/CHF OTC", "GBPCHF=X", "YAHOO"),
    ("GER 30 OTC", "^GDAXI", "YAHOO"), ("Intel OTC", "INTC", "YAHOO"),
    ("JP 225 OTC", "^N225", "YAHOO"), ("Microsoft OTC", "MSFT", "YAHOO"),
    ("Nike OTC", "NKE", "YAHOO"), ("NZD/CHF OTC", "NZDCHF=X", "YAHOO"),
    ("NZD/JPY OTC", "NZDJPY=X", "YAHOO"), ("US500/JP225 OTC", "^GSPC", "YAHOO"),
    ("USD/INR OTC", "USDINR=X", "YAHOO"), ("Crude Oil WTI OTC", "CL=F", "YAHOO"),
    ("XAUUSD OTC", "GC=F", "YAHOO"), ("AIG OTC", "AIG", "YAHOO"),
    ("Airlines OTC", "AAL", "YAHOO"), ("Alibaba OTC", "BABA", "YAHOO"),
    ("Apple OTC", "AAPL", "YAHOO"), ("Sandisk OTC", "SNDK", "YAHOO"),
    ("AUS 200 OTC", "^AXJO", "YAHOO"), ("Anthropic OTC", "AI", "YAHOO"),
    ("Cannabis OTC", "MJ", "YAHOO"), ("Casino OTC", "CZR", "YAHOO"),
    ("Meta OTC", "META", "YAHOO"), ("Formula One Group OTC", "FWONK", "YAHOO"),
    ("Google OTC", "GOOGL", "YAHOO"), ("Goldman Sachs OTC", "GS", "YAHOO"),
    ("HK 33 OTC", "^HSI", "YAHOO"), ("JPMorgan Chase OTC", "JPM", "YAHOO"),
]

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
        except Exception:
            continue
    return None

def get_datos_yahoo(ticker):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=1d&interval=1m"
        r = requests.get(url, timeout=8, headers={"User-Agent": "Mozilla/5.0"}).json()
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
    if avg_gain == 0: return 0
    return 100 - (100 / (1 + avg_gain / avg_loss))

def analizar(activo):
    try:
        nombre, simbolo, fuente = activo
        precios = get_datos_binance(simbolo) if fuente == "BINANCE" else get_datos_yahoo(simbolo)
        if not precios: return None
        precio = precios[-1]
        ultimos20 = precios[-20:]
        sma = sum(ultimos20)/20
        desv = math.sqrt(sum((x-sma)**2 for x in ultimos20)/20)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        ancho = banda_sup - banda_inf
        posicion = (precio - banda_inf) / ancho if ancho > 0 else 0.5
        return {"par": nombre, "precio": precio, "rsi": round(rsi_calc(precios),1),
                "banda_inf": round(banda_inf,4), "banda_sup": round(banda_sup,4),
                "posicion": round(posicion,3)}
    except Exception as e:
        print("Error analizar", e, flush=True)
        return None

def senal():
    analizados=[]
    for a in ACTIVOS:
        d = analizar(a)
        if d: analizados.append(d)
        time.sleep(0.2)
    print("Analizados:", len(analizados), "de", len(ACTIVOS), flush=True)
    if not analizados:
        return "⚠️ No pude conectar ahora, reintentando en 5 minutos."
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    hora_actual = ahora.strftime("%I:%M:%S %p")
    candidatos = []
    for d in analizados:
        if d["rsi"] >= 95 and d["posicion"] >= 0.85:
            # Binance dice venta con RSI 100, en Exnova ya bajo: COMPRA al contrario
            candidatos.append({**d, "direccion": "COMPRA", "invertida": True, "fuerza": 100 + d["rsi"]})
        elif d["rsi"] <= 5 and d["posicion"] <= 0.15:
            # Binance dice compra con RSI 0, en Exnova ya subio: VENTA al contrario
            candidatos.append({**d, "direccion": "VENTA", "invertida": True, "fuerza": 100 + (100 - d["rsi"])})
        elif 20 <= d["rsi"] <= 35 and d["posicion"] <= 0.15:
            candidatos.append({**d, "direccion": "COMPRA", "invertida": False, "fuerza": round((35 - d["rsi"]) + (0.15 - d["posicion"]) * 100)})
        elif 65 <= d["rsi"] <= 80 and d["posicion"] >= 0.85:
            candidatos.append({**d, "direccion": "VENTA", "invertida": False, "fuerza": round((d["rsi"] - 65) + (d["posicion"] - 0.85) * 100)})
    if not candidatos:
        return f"⏳ SIN ENTRADA - ESPERAR\n\nAnalice {len(analizados)} activos y ninguno dio con la estrategia.\n\nAhora son: {hora_actual}\nVuelvo a analizar en 5 minutos. No entres en nada."
    candidatos.sort(key=lambda x: x["fuerza"], reverse=True)
    mejor = candidatos[0]
    par = mejor["par"]; par_base = par.replace(" OTC","")
    rsi = mejor["rsi"]; precio = mejor["precio"]
    entrada_dt = (ahora + datetime.timedelta(minutes=2)).replace(second=0, microsecond=0)
    entrada = entrada_dt.strftime("%I:%M %p")
    if mejor["direccion"] == "COMPRA":
        direccion = "🟢 COMPRA - LONG 🟢"
    else:
        direccion = "🔴 VENTA - SHORT 🔴"
    if mejor["invertida"]:
        mot = f"⚠️ SENAL INVERTIDA: Binance toco RSI {rsi} y decia lo contrario, pero en Exnova ya se movio. Por eso entras al contrario: {mejor['direccion']}."
    elif mejor["direccion"] == "COMPRA":
        mot = f"RSI en {rsi} y precio pegado a la banda inferior {mejor['banda_inf']}. Dio con la estrategia de compra."
    else:
        mot = f"RSI en {rsi} y precio pegado a la banda superior {mejor['banda_sup']}. Dio con la estrategia de venta."
    return f"📊 SENAL CON ESTRATEGIA - OTC 1M\n\nPar: {par}\nTipo: 🔴 OTC - En Exnova buscalo como {par}\nDireccion: {direccion}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\nAhora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nPrecio en Binance: {precio}\nRSI en Binance: {rsi}\nActivos que dieron: {len(candidatos)} de {len(analizados)} analizados\n\n🧠 POR QUE:\n{mot}\n\n👉 En Exnova busca {par_base} OTC a las {entrada} en punto. Velas 1M y operacion 1M."

time.sleep(5)
enviar("✅ Bot V20 - Igual que el V19, pero si Binance toca RSI 100 manda COMPRA al contrario y si toca RSI 0 manda VENTA")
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
