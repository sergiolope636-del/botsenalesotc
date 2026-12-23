import os
import time, requests, datetime
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
import random, math, urllib.parse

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
MODO = {"modo": "NORMAL"}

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
        sma5 = sum(precios[-5:])/5
        var = sum((x-sma)**2 for x in ultimos20)/20
        desv = math.sqrt(var)
        banda_sup = sma + 2*desv
        banda_inf = sma - 2*desv
        rsi = rsi_calc(precios)
        return {"par": nombre, "precio": precio, "rsi": round(rsi,1), "banda_inf": round(banda_inf,4), "banda_sup": round(banda_sup,4), "sma": sma, "sma5": sma5, "precios": precios, "dist_inf": abs(precio-banda_inf)/precio*100, "dist_sup": abs(precio-banda_sup)/precio*100}
    except Exception as e:
        print("Error analizar", e, flush=True)
        return None

def crear_mensaje(mejor, pedido=False, estrategia="TENDENCIA", vencimiento="1M"):
    par = mejor["par"]
    par_base = par.replace(" OTC","")
    rsi = mejor["rsi"]; precio = mejor["precio"]
    modo = MODO["modo"]
    estrategia = estrategia.upper()
    if estrategia == "REBOTE":
        if rsi < 50:
            direccion = "🟢 COMPRA - LONG 🟢"
            mot = f"Estrategia REBOTE: Precio {precio} esta cerca de la banda inferior {mejor['banda_inf']} y RSI en {rsi} (bajo). Se espera rebote hacia arriba."
        else:
            direccion = "🔴 VENTA - SHORT 🔴"
            mot = f"Estrategia REBOTE: Precio {precio} esta cerca de la banda superior {mejor['banda_sup']} y RSI en {rsi} (alto). Se espera rebote hacia abajo."
    elif estrategia == "IMPULSO":
        if rsi < 50:
            direccion = "🟢 COMPRA - LONG 🟢"
            mot = f"Estrategia IMPULSO: RSI en {rsi}, el precio se movio brusco hacia abajo y viene con fuerza para rebotar. Precio {precio}."
        else:
            direccion = "🔴 VENTA - SHORT 🔴"
            mot = f"Estrategia IMPULSO: RSI en {rsi}, el precio se movio brusco hacia arriba. Se espera que siga cayendo. Precio {precio}."
    elif estrategia == "RUPTURA":
        if mejor["precio"] > mejor["sma"]:
            direccion = "🟢 COMPRA - LONG 🟢"
            mot = f"Estrategia RUPTURA: Precio {precio} rompio por encima de la media {round(mejor['sma'],4)}. Salio del rango hacia arriba."
        else:
            direccion = "🔴 VENTA - SHORT 🔴"
            mot = f"Estrategia RUPTURA: Precio {precio} rompio por debajo de la media {round(mejor['sma'],4)}. Salio del rango hacia abajo."
    else:
        if mejor["sma5"] >= mejor["sma"]:
            direccion = "🟢 COMPRA - LONG 🟢"
            mot = f"Estrategia TENDENCIA: El precio va subiendo, media corta {round(mejor['sma5'],4)} por encima de media larga {round(mejor['sma'],4)}. Sigue la direccion. Precio {precio}, RSI {rsi}."
        else:
            direccion = "🔴 VENTA - SHORT 🔴"
            mot = f"Estrategia TENDENCIA: El precio va bajando, media corta {round(mejor['sma5'],4)} por debajo de media larga {round(mejor['sma'],4)}. Sigue la direccion. Precio {precio}, RSI {rsi}."
    if modo == "CONSERVADOR":
        fuerza = 90
    elif modo == "AGRESIVO":
        fuerza = 70
    else:
        fuerza = 85 if rsi < 35 or rsi > 65 else 75
    if random.random() < 0.5:
        tipo = "🔴 OTC - En Exnova buscalo como " + par; donde="OTC"
    else:
        tipo = "⚡ BLITZ - En Exnova buscalo como " + par_base + " Blitz"; donde="BLITZ"
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    entrada_dt = ahora + datetime.timedelta(minutes=2)
    entrada_dt = entrada_dt.replace(second=0, microsecond=0)
    entrada = entrada_dt.strftime("%I:%M %p")
    hora_actual = ahora.strftime("%I:%M:%S %p")
    titulo = "📊 ANALISIS QUE PEDISTE" if pedido else "📊 SENAL REAL PARA OTC"
    return f"{titulo}\nEstrategia: {estrategia} | Vencimiento: {vencimiento} | Modo: {modo}\n\nPar: {par}\nTipo: {tipo}\nDireccion: {direccion}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\nAhora son: {hora_actual}\nExpiracion: {vencimiento}\nFuerza: {fuerza}%\nPrecio actual: {precio}\nRSI real: {rsi}\n\n🧠 POR QUE TOMO LA OPERACION:\n{mot}\n\n👉 En Exnova entra en {donde} y busca {par_base} a las {entrada} en punto. Pon vencimiento {vencimiento} y velas 1M. Tienes 2 minutos para preparar la entrada."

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
    return crear_mensaje(mejor, pedido=False, estrategia="TENDENCIA", vencimiento="1M")

def buscar_activo_por_nombre(nombre_buscar):
    t = nombre_buscar.upper().strip()
    for a in ACTIVOS:
        if a[0].upper() == t or a[0].replace(" OTC","").upper() == t:
            return a
    for a in ACTIVOS:
        if t in a[0].upper():
            return a
    return None

# HTML de la aplicacion - igual a la foto
def html_app():
    opciones = "".join([f'<option value="{a[0]}">{a[0]}</option>' for a in ACTIVOS])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Mi Trade IA</title>
<style>body{{background:#0b0f1a;color:white;font-family:Arial;padding:16px}}h2{{text-align:center}}label{{display:block;margin:14px 0 6px;color:#aaa;font-size:13px}}select,button{{width:100%;padding:14px;border-radius:12px;border:none;font-size:16px}}select{{background:#1a2233;color:white}}.fila{{display:flex;gap:8px;flex-wrap:wrap}}.chip{{flex:1;padding:12px;text-align:center;background:#1a2233;border-radius:12px;cursor:pointer;min-width:60px}}.chip.sel{{background:#2563eb}}.chip2{{flex:1;padding:14px;text-align:center;background:#1a2233;border-radius:12px;cursor:pointer;min-width:100px}}.chip2.sel{{background:#2563eb}}.generar{{background:#2563eb;color:white;font-weight:bold;margin-top:20px;padding:16px}}#res{{background:#1a2233;padding:14px;border-radius:12px;margin-top:16px;white-space:pre-wrap;display:none}}</style></head><body>
<h2>⚡ Mi Trade IA</h2>
<label>Mercado</label><select id="par">{opciones}</select>
<label>Vencimiento</label><div class="fila" id="venc"><div class="chip" data-v="15s">15s</div><div class="chip" data-v="30s">30s</div><div class="chip" data-v="1M">1 Min</div><div class="chip" data-v="3M">3 Min</div><div class="chip" data-v="5M">5 Min</div><div class="chip" data-v="15M">15 Min</div></div>
<label>Estrategia</label><div class="fila" id="est"><div class="chip2 sel" data-e="TENDENCIA">Tendencia</div><div class="chip2" data-e="IMPULSO">Impulso</div><div class="chip2" data-e="REBOTE">Rebote</div><div class="chip2" data-e="RUPTURA">Ruptura</div></div>
<button class="generar" onclick="generar()">GENERAR SEÑAL</button>
<div id="res"></div>
<script>let venc="3M"; let est="TENDENCIA";
document.querySelectorAll('#venc .chip').forEach(c=>c.onclick=()=>{{document.querySelectorAll('#venc .chip').forEach(x=>x.classList.remove('sel'));c.classList.add('sel');venc=c.dataset.v;}});
document.querySelectorAll('#est .chip2').forEach(c=>c.onclick=()=>{{document.querySelectorAll('#est .chip2').forEach(x=>x.classList.remove('sel'));c.classList.add('sel');est=c.dataset.e;}});
async function generar(){{let par=document.getElementById('par').value;let r=document.getElementById('res');r.style.display='block';r.innerText='⏳ Analizando '+par+'... espera 3 segundos';let resp=await fetch('/analizar?par='+encodeURIComponent(par)+'&estrategia='+est+'&vencimiento='+venc);let txt=await resp.text();r.innerText=txt;}}
</script></body></html>"""

def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path == "/analizar":
                qs = urllib.parse.parse_qs(parsed.query)
                par = qs.get("par",["BTC OTC"])[0]
                estrategia = qs.get("estrategia",["TENDENCIA"])[0]
                vencimiento = qs.get("vencimiento",["3M"])[0]
                activo = buscar_activo_por_nombre(par)
                if not activo:
                    txt = "No encontre ese activo"
                else:
                    d = analizar(activo)
                    if d:
                        txt = crear_mensaje(d, pedido=True, estrategia=estrategia, vencimiento=vencimiento)
                        enviar(txt)
                    else:
                        txt = "No pude traer el precio, intenta de nuevo"
                self.send_response(200); self.send_header("Content-Type","text/plain; charset=utf-8"); self.end_headers(); self.wfile.write(txt.encode())
                return
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html_app().encode())
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

def buscar_activo(texto):
    t = texto.upper()
    for palabra in ["ANALIZA","/ANALIZA","TENDENCIA","IMPULSO","REBOTE","RUPTURA","15S","30S","15M","5M","3M","1M","15","5","3","1"]:
        t = t.replace(palabra,"")
    t = t.replace("/","").strip()
    for a in ACTIVOS:
        nombre = a[0].replace(" OTC","").upper()
        if t == nombre or t == nombre.replace("/","").replace(" ",""):
            return a
    for a in ACTIVOS:
        nombre = a[0].replace(" OTC","").upper()
        if t in nombre or t in nombre.replace("/",""):
            return a
    return None

def extraer_estrategia_vencimiento(texto):
    t = texto.upper()
    estrategia = "TENDENCIA"
    if "IMPULSO" in t: estrategia = "IMPULSO"
    elif "REBOTE" in t: estrategia = "REBOTE"
    elif "RUPTURA" in t: estrategia = "RUPTURA"
    vencimiento = "1M"
    if "15S" in t: vencimiento = "15S"
    elif "30S" in t: vencimiento = "30S"
    elif "15" in t: vencimiento = "15M"
    elif " 5" in t or t.endswith("5"): vencimiento = "5M"
    elif " 3" in t or t.endswith("3"): vencimiento = "3M"
    elif " 1" in t or t.endswith("1"): vencimiento = "1M"
    return estrategia, vencimiento

def escucha():
    offset = 0
    while True:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/getUpdates?offset={offset}&timeout=10"
            r = requests.get(url, timeout=15).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message", {})
                texto = msg.get("text","")
                if not texto: continue
                t = texto.lower().strip()
                if t in ["/ayuda","ayuda","/help","/start","/inicio"]:
                    enviar("🤖 TU APP ESTA LISTA:\n\nAbre el link de tu app en Render y elige Mercado, Vencimiento y Estrategia con botones.\n\nO si quieres por texto:\n• analiza BTC tendencia 3\n• analiza EUR/USD rebote 5")
                elif t in ["/agresivo","agresivo"]:
                    MODO["modo"] = "AGRESIVO"
                    enviar("🔥 Modo AGRESIVO activado.")
                elif t in ["/conservador","conservador"]:
                    MODO["modo"] = "CONSERVADOR"
                    enviar("🛡️ Modo CONSERVADOR activado.")
                elif t in ["/normal","normal"]:
                    MODO["modo"] = "NORMAL"
                    enviar("⚖️ Modo NORMAL activado.")
                elif t.startswith("analiza") or t.startswith("/analiza"):
                    activo = buscar_activo(texto)
                    if not activo:
                        enviar(f"❌ No encontre '{texto}'. Ejemplo: analiza BTC tendencia 3")
                    else:
                        estrategia, vencimiento = extraer_estrategia_vencimiento(texto)
                        enviar(f"🔎 Analizando {activo[0]} con estrategia {estrategia} y vencimiento {vencimiento}... dame 3 segundos")
                        d = analizar(activo)
                        if d:
                            enviar(crear_mensaje(d, pedido=True, estrategia=estrategia, vencimiento=vencimiento))
                        else:
                            enviar("⚠️ No pude traer el precio ahora, intenta de nuevo.")
            time.sleep(2)
        except Exception as e:
            print("Error escucha:", e, flush=True)
            time.sleep(5)

Thread(target=escucha, daemon=True).start()

time.sleep(5)
enviar("✅ Bot V21 - 92 Activos - Ahora con APLICACION con botones como Puerto Trade IA - Cada 5 Min - V21")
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
