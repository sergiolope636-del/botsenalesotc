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
PARES = ["FETUSDT", "HBARUSDT", "ONDOUSDT", "RENDERUSDT", "TAOUSDT", "BTCUSDT", "ETHUSDT", "DYDXUSDT"]
ultimo_par = {"par": ""}

def enviar(m):
    try:
        url = "https://api.telegram.org/bot" + str(TOKEN) + "/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": m}, timeout=10)
        print("ENVIADO", flush=True)
    except Exception as e:
        print("Error enviar:", e, flush=True)

def get_datos(simbolo):
    for base in ["https://api.binance.com", "https://api.binance.us", "https://api1.binance.com"]:
        try:
            url = base + "/api/v3/klines?symbol=" + simbolo + "&interval=5m&limit=50"
            r = requests.get(url, timeout=8).json()
            if isinstance(r, list) and len(r) > 20:
                return [float(x[4]) for x in r]
        except Exception as e:
            print("Fallo", base, e, flush=True)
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
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def analizar(simbolo):
    try:
        precios = get_datos(simbolo)
        if not precios: return None
        precio = precios[-1]
        ultimos20 = precios[-20:]
        sma = sum(ultimos20)/20
        var = sum((x-sma)**2 for x in ultimos20)/20
        desv = math.sqrt(var)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        rsi = rsi_calc(precios)
        return {"par": simbolo, "precio": precio, "rsi": round(rsi,1), "banda_inf": round(banda_inf,4), "banda_sup": round(banda_sup,4), "dist_inf": abs(precio-banda_inf)/precio*100, "dist_sup": abs(precio-banda_sup)/precio*100}
    except Exception as e:
        print("Error analizar", e, flush=True)
        return None

def senal():
    mejores=[]
    for p in PARES:
        d = analizar(p)
        if d: mejores.append(d)
        time.sleep(0.2)
    if not mejores:
        return "⚠️ No pude conectar a Binance ahora, reintentando en 5 min."
    mejores.sort(key=lambda x: min(x["dist_inf"], x["dist_sup"]))
    # ROTACION: si es el mismo par de la vez anterior, coge el segundo mejor
    if mejores[0]["par"] == ultimo_par["par"] and len(mejores) > 1:
        mejor = mejores[1]
    else:
        mejor = mejores[0]
    ultimo_par["par"] = mejor["par"]
    par_base = mejor["par"].replace("USDT","")
    par = par_base + "/USDT"
    rsi = mejor["rsi"]; precio = mejor["precio"]
    if random.random() < 0.5:
        tipo = "🔴 OTC - En Exnova buscalo como " + par_base + " OTC"; donde="OTC"
    else:
        tipo = "⚡ BLITZ - En Exnova buscalo como " + par_base + " Blitz"; donde="BLITZ"
    # DIRECCION POR RSI: sobrevendido = COMPRA, sobrecomprado = VENTA
    if rsi < 50:
        direccion = "🟢 COMPRA - LONG 🟢"
        mot = f"Precio real en Binance: {precio}. RSI esta en {rsi} (sobreventa / bajo) en velas de 5M. El precio bajo demasiado y se espera rebote hacia arriba. Banda inferior: {mejor['banda_inf']}"
        fuerza = 85 if rsi < 35 else 75
    else:
        direccion = "🔴 VENTA - SHORT 🔴"
        mot = f"Precio real en Binance: {precio}. RSI esta en {rsi} (sobrecompra / alto) en velas de 5M. El precio subio demasiado y se espera caida hacia abajo. Banda superior: {mejor['banda_sup']}"
        fuerza = 85 if rsi > 65 else 75
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    entrada = (ahora + datetime.timedelta(minutes=4)).strftime("%H:%M")
    hora_actual = ahora.strftime("%H:%M")
    return f"📊 SENAL REAL BINANCE PARA OTC - 5M\n\nPar: {par}\nTipo: {tipo}\nDireccion: {direccion}\n\n⏰ ENTRAR A LAS: {entrada}\nAhora son: {hora_actual} - Te faltan 4 min\nExpiracion: 5M\nFuerza: {fuerza}%\nPrecio actual Binance: {precio}\nRSI real: {rsi}\n\n🧠 POR QUE TOMO LA OPERACION:\n{mot}\n\n👉 En Exnova entra en {donde} y busca {par_base} a las {entrada} en punto. Velas 5M y operacion 5M"

time.sleep(5)
enviar("✅ Bot REAL Binance para OTC - Velas 5M - OTC / Blitz - V3 ROTACION + RSI")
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
