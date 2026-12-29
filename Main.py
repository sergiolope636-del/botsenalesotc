import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import math, json
from urllib.parse import quote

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
    ("RENDER OTC", "RENDERUSDT"), ("PEPE OTC", "PEPEUSDT"),
    ("FET OTC", "FETUSDT"), ("ONDO OTC", "ONDOUSDT"),
    ("PENGU OTC", "PENGUUSDT"), ("DOGECOIN OTC", "DOGEUSDT"),
    ("Dogewifhat OTC", "WIFUSDT"), ("Cosmos OTC", "ATOMUSDT"),
    ("SUI OTC", "SUIUSDT"), ("BTC OTC", "BTCUSDT"),
    ("ETH OTC", "ETHUSDT"), ("SOL OTC", "SOLUSDT"),
    ("XRP OTC", "XRPUSDT"), ("ADA OTC", "ADAUSDT"),
    ("LINK OTC", "LINKUSDT"), ("SHIB OTC", "SHIBUSDT"),
    ("Floki OTC", "FLOKIUSDT"),
]

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
        print("ENVIADO", flush=True)
    except Exception as e:
        print("Error enviar:", e, flush=True)

def enviar_foto(foto_url, texto):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendPhoto"
        r = requests.post(url, json={"chat_id": CHAT_ID, "photo": foto_url, "caption": texto[:1024]}, timeout=15)
        if not r.json().get("ok"):
            enviar(texto)
        print("FOTO ENVIADA", flush=True)
    except Exception as e:
        print("Error foto:", e, flush=True)
        enviar(texto)

def crear_grafico(nombre, simbolo, direccion):
    try:
        velas = None
        for base in ["https://api.binance.com", "https://api.binance.us", "https://api1.binance.com"]:
            try:
                r = requests.get(base + "/api/v3/klines?symbol=" + simbolo + "&interval=1m&limit=25", timeout=8).json()
                if isinstance(r, list) and len(r) > 20:
                    velas = r
                    break
            except Exception:
                continue
        if not velas:
            return None
        cuerpos = []
        mechas = []
        colores = []
        for x in velas:
            apertura, alto, bajo, cierre = float(x[1]), float(x[2]), float(x[3]), float(x[4])
            if cierre == apertura:
                cierre = apertura * 1.0001
            cuerpos.append([apertura, cierre])
            mechas.append([bajo, alto])
            colores.append("#16c784" if cierre >= apertura else "#ea3943")
        minimo = min(float(x[3]) for x in velas)
        maximo = max(float(x[2]) for x in velas)
        margen = (maximo - minimo) * 0.25 if maximo > minimo else maximo * 0.01
        verde = direccion == "COMPRA"
        flecha = "COMPRA ▲" if verde else "VENTA ▼"
        color_titulo = "#16c784" if verde else "#ea3943"
        config = {
            "type": "bar",
            "data": {"labels": list(range(1, len(velas)+1)),
                     "datasets": [
                         {"data": mechas, "backgroundColor": colores, "borderColor": colores,
                          "borderWidth": 1, "barPercentage": 0.15, "categoryPercentage": 0.9},
                         {"data": cuerpos, "backgroundColor": colores, "borderColor": colores,
                          "borderWidth": 1, "barPercentage": 0.75, "categoryPercentage": 0.9}
                     ]},
            "options": {
                "title": {"display": True, "text": nombre + "  " + flecha, "fontSize": 24, "fontColor": color_titulo},
                "legend": {"display": False},
                "scales": {
                    "xAxes": [{"display": False, "stacked": True, "gridLines": {"display": False}}],
                    "yAxes": [{"stacked": False,
                               "ticks": {"min": minimo - margen, "max": maximo + margen, "fontColor": "#ffffff"},
                               "gridLines": {"color": "rgba(255,255,255,0.15)"}}]
                }
            }
        }
        return "https://quickchart.io/chart?w=800&h=500&bkg=rgb(17,24,39)&c=" + quote(json.dumps(config))
    except Exception as e:
        print("Error grafico:", e, flush=True)
        return None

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
        nombre, simbolo = activo
        precios = get_datos_binance(simbolo)
        if not precios: return None
        precio = precios[-1]
        ultimos20 = precios[-20:]
        sma = sum(ultimos20)/20
        desv = math.sqrt(sum((x-sma)**2 for x in ultimos20)/20)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        ancho = banda_sup - banda_inf
        posicion = (precio - banda_inf) / ancho if ancho > 0 else 0.5
        return {"par": nombre, "simbolo": simbolo, "precio": precio, "rsi": round(rsi_calc(precios),1),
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
        if d["rsi"] <= 35 and d["posicion"] <= 0.15:
            candidatos.append({**d, "direccion": "COMPRA",
                               "fuerza": round((35 - d["rsi"]) + (0.15 - d["posicion"]) * 100)})
        elif d["rsi"] >= 65 and d["posicion"] >= 0.85:
            candidatos.append({**d, "direccion": "VENTA",
                               "fuerza": round((d["rsi"] - 65) + (d["posicion"] - 0.85) * 100)})
    if not candidatos:
        return f"⏳ SIN ENTRADA - ESPERAR\n\nAnalice {len(analizados)} criptos y ninguna dio con la estrategia.\n\nAhora son: {hora_actual}\nVuelvo a analizar en 5 minutos. No entres en nada."
    candidatos.sort(key=lambda x: x["fuerza"], reverse=True)
    mejor = candidatos[0]
    par = mejor["par"]; par_base = par.replace(" OTC","")
    rsi = mejor["rsi"]; precio = mejor["precio"]
    fuerza_pct = min(100, 50 + mejor["fuerza"])
    barra = "█" * round(fuerza_pct/10) + "░" * (10 - round(fuerza_pct/10))
    nivel = "MUY FUERTE 💪" if fuerza_pct >= 85 else "FUERTE" if fuerza_pct >= 70 else "NORMAL"
    entrada_dt = (ahora + datetime.timedelta(minutes=3)).replace(second=0, microsecond=0)
    entrada = entrada_dt.strftime("%I:%M %p")
    direccion = "🟢 COMPRA - LONG 🟢" if mejor["direccion"] == "COMPRA" else "🔴 VENTA - SHORT 🔴"
    mot = f"Normal, sin invertir: Binance dice {mejor['direccion']} con RSI {rsi} en zona extrema, buscando rebote."
    texto = f"📊 SENAL NORMAL - OTC 1M\n\nPar: {par}\nTipo: 🔴 OTC - En Exnova buscalo como {par}\nDireccion: {direccion}\nFuerza de la senal: {fuerza_pct}% - {nivel}\n{barra}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\nAhora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nPrecio en Binance: {precio}\nRSI en Binance: {rsi}\nCriptos que dieron: {len(candidatos)} de {len(analizados)} analizadas\n\n🧠 POR QUE:\n{mot}\n\n👉 En Exnova busca {par_base} OTC a las {entrada} en punto. Velas 1M y operacion 1M."
    foto = crear_grafico(par, mejor["simbolo"], mejor["direccion"])
    return (foto, texto) if foto else texto

def enviar_senal():
    resultado = senal()
    if isinstance(resultado, tuple):
        enviar_foto(resultado[0], resultado[1])
    else:
        enviar(resultado)

time.sleep(5)
enviar("✅ Bot V25 - Normal sin invertir, 17 criptos confirmadas, demo")
print("Bot iniciado", flush=True)
time.sleep(10)
enviar_senal()
while True:
    try:
        print("Esperando 5 min...", flush=True)
        time.sleep(300)
        enviar_senal()
    except Exception as e:
        print(e, flush=True)
        time.sleep(10)
