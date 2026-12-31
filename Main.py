import os, time, requests, datetime, math, json
from threading import Thread
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs, quote

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
API = "https://api.telegram.org/bot" + str(TOKEN)
APP_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")

ACTIVOS = [
    ("RENDER OTC","RENDERUSDT"),("PEPE OTC","PEPEUSDT"),("FET OTC","FETUSDT"),
    ("ONDO OTC","ONDOUSDT"),("PENGU OTC","PENGUUSDT"),("DOGECOIN OTC","DOGEUSDT"),
    ("Dogewifhat OTC","WIFUSDT"),("Cosmos OTC","ATOMUSDT"),("SUI OTC","SUIUSDT"),
    ("BTC OTC","BTCUSDT"),("ETH OTC","ETHUSDT"),("SOL OTC","SOLUSDT"),
    ("XRP OTC","XRPUSDT"),("ADA OTC","ADAUSDT"),("LINK OTC","LINKUSDT"),
    ("SHIB OTC","SHIBUSDT"),("Floki OTC","FLOKIUSDT"),
]
FOTOS = {s:f"https://s2.coinmarketcap.com/static/img/coins/200x200/{i}.png" for s,i in [
    ("RENDERUSDT",5690),("PEPEUSDT",24478),("FETUSDT",3773),("ONDOUSDT",21159),
    ("PENGUUSDT",35336),("DOGEUSDT",74),("WIFUSDT",28752),("ATOMUSDT",3794),
    ("SUIUSDT",20947),("BTCUSDT",1),("ETHUSDT",1027),("SOLUSDT",5426),
    ("XRPUSDT",52),("ADAUSDT",2010),("LINKUSDT",1975),("SHIBUSDT",5994),("FLOKIUSDT",10804)]}
FOREX = [("⭐ EUR/USD OTC",("Y","EURUSD=X")),("⭐ GBP/USD OTC",("Y","GBPUSD=X")),
    ("⭐ AUD/CAD OTC",("Y","AUDCAD=X")),("⭐ USD/JPY OTC",("Y","JPY=X")),
    ("⭐ AUD/USD OTC",("Y","AUDUSD=X")),("⭐ USD/CAD OTC",("Y","USDCAD=X")),
    ("⭐ EUR/GBP OTC",("Y","EURGBP=X")),("⭐ GBP/JPY OTC",("Y","GBPJPY=X"))]
ACCIONES = [("American Express OTC",("Y","AXP")),("Boeing OTC",("Y","BA")),
    ("McDonald's OTC",("Y","MCD")),("Microsoft OTC",("Y","MSFT")),
    ("Coinbase Global OTC",("Y","COIN")),("Marathon Digital OTC",("Y","MARA")),
    ("Palantir OTC",("Y","PLTR")),("Intel OTC",("Y","INTC")),
    ("Johnson & Johnson OTC",("Y","JNJ")),("ExxonMobil OTC",("Y","XOM")),
    ("Amazon OTC",("Y","AMZN")),("Netflix OTC",("Y","NFLX"))]
CRIPTO = [(n,("B",s)) for n,s in ACTIVOS] + [("Solana OTC",("B","SOLUSDT")),("Cardano OTC",("B","ADAUSDT"))]
OTROS = [("AUS 200 OTC",("Y","^AXJO")),("100 GBP OTC",("Y","^FTSE")),
    ("Brent Oil OTC",("Y","BZ=F")),("WTI Crude Oil OTC",("Y","CL=F")),
    ("Silver OTC",("Y","SI=F")),("Gold OTC",("Y","GC=F"))]
MODOS = {
    "trend": ("Trend","BRONCE",FOREX+CRIPTO),
    "quantum": ("Quantum","PLATA",FOREX),
    "pulse": ("Pulse","ORO",CRIPTO),
    "wall": ("Wall Street","ORO",ACCIONES+OTROS),
    "expo": ("EXPOPRIME","DIAMANTE",FOREX+ACCIONES+CRIPTO+OTROS),
}

def precios_binance(simbolo, intervalo="1m"):
    for base in ["https://api.binance.com","https://api.binance.us","https://api1.binance.com"]:
        try:
            r = requests.get(f"{base}/api/v3/klines?symbol={simbolo}&interval={intervalo}&limit=100", timeout=8).json()
            if isinstance(r, list) and len(r) > 30: return [float(x[4]) for x in r]
        except Exception: continue
    return None

def precios_yahoo(simbolo, intervalo="1m"):
    try:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{quote(simbolo)}",
            params={"interval": intervalo, "range": "5d" if intervalo in ("15m","30m") else "1d"},
            headers={"User-Agent":"Mozilla/5.0"}, timeout=8).json()
        cierres = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        p = [float(x) for x in cierres if x]
        return p if len(p) > 30 else None
    except Exception: return None

def ema(p, n):
    k = 2/(n+1); v = p[0]
    for x in p[1:]: v = x*k + v*(1-k)
    return v

def rsi_calc(p, periodo=14):
    g=[]; l=[]
    for i in range(1,len(p)):
        d = p[i]-p[i-1]; g.append(d if d>=0 else 0); l.append(-d if d<0 else 0)
    ag = sum(g[-periodo:])/periodo; al = sum(l[-periodo:])/periodo
    if al == 0: return 100
    if ag == 0: return 0
    return 100 - (100/(1+ag/al))

def confianza_historica(p, direccion, es_caso):
    casos = 0; ganados = 0
    for i in range(30, len(p)-1):
        if es_caso(p[:i+1]):
            casos += 1
            if (direccion == "COMPRA" and p[i+1] > p[i]) or (direccion == "VENTA" and p[i+1] < p[i]):
                ganados += 1
    confianza = round(ganados/casos*100) if casos else 0
    return confianza, casos, ganados

def analizar_manual(modo, fuente_simbolo):
    fuente, simbolo = fuente_simbolo
    intervalo = "5m" if modo == "wall" else "1m"
    p = precios_binance(simbolo, intervalo) if fuente=="B" else precios_yahoo(simbolo, intervalo)
    if not p: return None
    tendencia = "alcista" if ema(p,12) > ema(p,26) else "bajista"
    rsi = round(rsi_calc(p),1)
    zona = "sobrecompra" if rsi >= 70 else "sobreventa" if rsi <= 30 else "neutral"
    cambios = [abs(p[i]-p[i-1])/p[i-1]*100 for i in range(len(p)-14, len(p))]
    vol = sum(cambios)/len(cambios)
    volatilidad = "alta" if vol > 0.08 else "media" if vol > 0.03 else "baja"
    def votos_de(q):
        r = rsi_calc(q)
        return [1 if ema(q,12) > ema(q,26) else -1, 1 if r > 50 else -1,
                1 if ema(q,12)-ema(q,26) > 0 else -1, 1 if q[-1]-q[-4] > 0 else -1]
    votos = votos_de(p)
    suma = sum(votos)
    direccion = "COMPRA" if suma >= 0 else "VENTA"
    votos_tf = []
    detalle_tf = []
    for intervalo_tf in ["1m","5m","15m","30m"]:
        q = precios_binance(simbolo, intervalo_tf) if fuente=="B" else precios_yahoo(simbolo, intervalo_tf)
        if q and len(q) > 30:
            v = 1 if ema(q,12) > ema(q,26) else -1
            votos_tf.append(v)
            detalle_tf.append(intervalo_tf + (" alcista" if v > 0 else " bajista"))
    temporalidades = " · ".join(detalle_tf)
    if votos_tf and sum(votos_tf) != 0:
        direccion = "COMPRA" if sum(votos_tf) > 0 else "VENTA"
        tendencia = "alcista" if sum(votos_tf) > 0 else "bajista"
    confianza, casos, ganados = confianza_historica(p, direccion,
        lambda q: (sum(votos_de(q)) >= 0) == (direccion == "COMPRA") and abs(sum(votos_de(q))) >= abs(suma))
    return {"tendencia":tendencia,"rsi":rsi,"zona":zona,"volatilidad":volatilidad,
            "direccion":direccion,"temporalidades":temporalidades,
            "fuerza":confianza,"casos":casos,"ganados":ganados,
            "votos":votos,"precio":p[-1]}

DATOS_APP = json.dumps({k:{"nombre":v[0],"nivel":v[1],
    "activos":[a[0] for a in v[2]]} for k,v in MODOS.items()}, ensure_ascii=False)

HTML = """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<title>EXPOPRIME</title><style>
*{box-sizing:border-box;font-family:Arial,sans-serif}body{margin:0;background:#0b1622;color:#fff}
.banner{background:linear-gradient(180deg,#123a8a,#081a3d);padding:34px 16px;text-align:center}
.banner h1{margin:0;font-size:30px}.banner p{margin:6px 0 0;letter-spacing:2px;font-weight:bold}
.naranja{background:radial-gradient(circle at 50% 0,#ff8a00,#3a1500 70%)}
.roja{background:radial-gradient(circle at 50% 0,#ff2233,#200005 75%)}
.verde{background:radial-gradient(circle at 50% 0,#00c853,#00240f 75%)}
.circulo{width:74px;height:74px;border:4px solid #fff;border-radius:50%;margin:0 auto 14px;
display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:bold}
.lista{padding:14px}.btn{display:block;width:100%;padding:16px;margin:0 0 10px;border:0;border-radius:12px;
background:#24384d;color:#fff;font-size:17px;text-align:left}
.btn:active{background:#31506e}.desc{font-size:13px;opacity:.75;margin-top:4px}
.grid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;padding:14px}
.grid .btn{text-align:center;margin:0}.dos{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.dos .btn{text-align:center}.info{padding:16px;font-size:17px;line-height:1.7}
.barra{height:14px;background:#24384d;border-radius:8px;overflow:hidden;margin:14px 0}
.barra div{height:100%;width:0;background:#ffb300;transition:width .7s}
</style></head><body><div id="app"></div><script>
const MODOS=__DATOS__;let modo=null,mercado=null,activo=null,exp=null;
const app=document.getElementById('app');
try{Telegram.WebApp.ready();Telegram.WebApp.expand()}catch(e){}
function pantalla(clase,titulo,sub,contenido){
 app.innerHTML=`<div class="banner ${clase}"><h1>${titulo}</h1><p>${sub}</p></div>${contenido}`;
 window.scrollTo(0,0)}
function menu(){
 let b=Object.entries(MODOS).map(([k,v])=>
  `<button class="btn" onclick="elegirModo('${k}')">✅ ${v.nombre}
   <div class="desc">${k=='trend'?'Indicador de tendencia':k=='quantum'?'Forex · Tendencia, RSI y volatilidad':
   k=='pulse'?'Cripto · Solo cuando coinciden tres algoritmos':k=='wall'?'Acciones e índices · Consenso en 5 min':
   'Todos los mercados · Solo indicadores fuertes'}</div></button>`).join('');
 pantalla('','EXPOPRIME','PASO 1 · INDICADOR',`<div class="lista">${b}</div>`)}
function elegirModo(k){modo=k;
 pantalla('','Elige un mercado','PASO 2 · MERCADO',`<div class="lista">
 <div class="dos"><button class="btn" onclick="elegirMercado('OTC')">OTC (24/7)</button>
 <button class="btn" onclick="elegirMercado('Real')">Mercado real</button></div>
 <button class="btn" onclick="menu()">⬅️ Atrás</button></div>`)}
function elegirMercado(m){mercado=m;
 let b=MODOS[modo].activos.map((a,i)=>`<button class="btn" onclick="elegirActivo(${i})">${a}</button>`).join('');
 pantalla('','Elige un activo','PASO 3 · ACTIVO',`<div class="lista">${b}
 <button class="btn" onclick="elegirModo(modo)">⬅️ Atrás</button></div>`)}
function elegirActivo(i){activo=i;
 let exps=['30 seg','1 min','3 min','5 min','15 min','30 min'];
 let b=exps.map(x=>`<button class="btn" onclick="generar('${x}')">${x}</button>`).join('');
 pantalla('','Elige la expiración','PASO 4 · EXPIRACIÓN',`<div class="grid">${b}</div>
 <div class="lista"><button class="btn" onclick="elegirMercado(mercado)">⬅️ Atrás</button></div>`)}
async function generar(x){exp=x;let nombre=MODOS[modo].activos[activo].replace('⭐ ','');
 pantalla('naranja','Generando indicador','NIVEL '+MODOS[modo].nivel,
 `<div class="info">⚡ Generando indicador — ${nombre}<br>${MODOS[modo].nombre} · ⏱ ${exp}
 <div class="barra"><div id="bar"></div></div><b id="pct">0%</b><div id="pasos"></div></div>`);
 let datos=null;
 fetch(`/api/senal?modo=${modo}&activo=${activo}`).then(r=>r.json()).then(d=>datos=d);
 let textos=['Cotizaciones OTC conectadas','Velas: 1m · 5m · 15m · 30m'];
 for(let i=0;i<6;i++){await new Promise(r=>setTimeout(r,800));
  if(i==2&&datos)textos.push('Tendencia (EMA 12/26): '+datos.tendencia);
  if(i==2&&datos&&datos.temporalidades)textos.push('Temporalidades: '+datos.temporalidades);
  if(i==3&&datos&&modo!='trend')textos.push('RSI (14): '+datos.rsi+' '+datos.zona);
  if(i==4&&datos&&modo!='trend')textos.push('Volatilidad: '+datos.volatilidad);
  if(i==5&&datos)textos.push('Confianza real del indicador: '+datos.fuerza+'% ('+datos.ganados+' de '+datos.casos+' casos parecidos)');
  let pct=Math.round((i+1)/6*100);
  document.getElementById('bar').style.width=pct+'%';
  document.getElementById('pct').textContent=pct+'%';
  document.getElementById('pasos').innerHTML=textos.map(t=>'▸ '+t).join('<br>')}
 while(!datos)await new Promise(r=>setTimeout(r,500));
 final(datos,nombre)}
function final(d,nombre){
 let botones=`<div class="lista"><button class="btn" style="text-align:center">🌐 Abrir plataforma</button>
 <div class="dos"><button class="btn" onclick="generar(exp)">🔄 Nuevo indicador</button>
 <button class="btn" onclick="elegirMercado(mercado)">⚙️ Cambiar parámetros</button></div>
 <button class="btn" style="text-align:center" onclick="menu()">🏠 Menú</button></div>`;
 if(d.error||(modo=='pulse'&&!(d.votos[0]==d.votos[1]&&d.votos[1]==d.votos[2]))||(modo=='expo'&&d.fuerza<70)){
  pantalla('naranja','Sin entrada','ESPERAR',`<div class="info">⏳ ${MODOS[modo].nombre} · ${nombre}<br>
  ${d.error?'No pude conectar con las cotizaciones.':'Los indicadores no coincidieron o no es fuerte.'}</div>${botones}`);return}
 let arriba=d.direccion=='COMPRA';
 let puntos='●'.repeat(Math.floor(d.fuerza/10))+'○'.repeat(10-Math.floor(d.fuerza/10));
 let hora=new Date().toUTCString().slice(17,25)+' UTC';
 app.innerHTML=`<div class="banner ${arriba?'verde':'roja'}">
 <div class="circulo">${arriba?'↑':'↓'}</div><h1>Indicador: ${arriba?'ARRIBA':'ABAJO'}</h1>
 <p>${arriba?'CALL · COMPRA':'PUT · VENTA'}</p></div>
 <div class="info">🏆 ${MODOS[modo].nombre.toUpperCase()} · ${nombre}<br>
 ${arriba?'🟢 ARRIBA':'🔴 ABAJO'}<br>⏱ Expiración: ${exp}<br>
 📊 ${d.temporalidades||''}<br>
 💪 Fuerza del indicador: ${d.fuerza>=70?'Fuerte':d.fuerza>=50?'Media':'Débil'}<br>${puntos} ${d.fuerza}%<br>🕐 ${hora}</div>${botones}`}
menu();menu();
</script></body></html>""".replace("__DATOS__", DATOS_APP)
def keep_alive():
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urlparse(self.path)
            if u.path == "/api/senal":
                q = parse_qs(u.query)
                modo = q.get("modo",["trend"])[0]
                idx = int(q.get("activo",["0"])[0])
                d = analizar_manual(modo, MODOS[modo][2][idx][1])
                body = json.dumps(d or {"error": True}).encode()
                self.send_response(200); self.send_header("Content-Type","application/json")
                self.end_headers(); self.wfile.write(body); return
            body = HTML.encode()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(body)
        def log_message(self, *a): pass
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()
Thread(target=keep_alive, daemon=True).start()

def tg(metodo, **kw):
    try: return requests.post(f"{API}/{metodo}", json=kw, timeout=15).json()
    except Exception as e: print(metodo, e, flush=True); return {}

def enviar(m, chat=None, botones=None):
    kw = {"chat_id": chat or CHAT_ID, "text": m}
    if botones: kw["reply_markup"] = {"inline_keyboard": botones}
    return tg("sendMessage", **kw)

def abrir_app(chat):
    if APP_URL:
        enviar("📱 EXPOPRIME\n\nToca el botón y se abre la aplicación completa:",
               chat, [[{"text":"📱 Abrir aplicación","web_app":{"url":APP_URL}}]])
    else:
        enviar("⚠️ Falta la URL de Render. Revisa que el servicio sea Web Service.", chat)

def escuchar():
    offset = 0
    while True:
        try:
            r = requests.get(f"{API}/getUpdates", params={"offset":offset,"timeout":30}, timeout=35).json()
            for u in r.get("result",[]):
                offset = u["update_id"]+1
                if "message" in u:
                    chat = u["message"]["chat"]["id"]
                    texto = u["message"].get("text","")
                    if texto.startswith("/start") or texto == "🏠 Menú":
                        tg("sendMessage", chat_id=chat, text="👇 Botón fijo activado",
                           reply_markup={"keyboard":[[{"text":"🏠 Menú"}]],
                                         "resize_keyboard":True,"is_persistent":True})
                        abrir_app(chat)
        except Exception as e:
            print("escuchar", e, flush=True); time.sleep(5)

def enviar_con_foto(m, simbolo):
    foto = FOTOS.get(simbolo)
    if foto:
        r = tg("sendPhoto", chat_id=CHAT_ID, photo=foto, caption=m)
        if r.get("ok"): return
    enviar(m)
def analizar(activo):
    nombre, simbolo = activo; p = precios_binance(simbolo)
    if not p: return None
    precio = p[-1]; ult = p[-20:]; sma = sum(ult)/20
    desv = math.sqrt(sum((x-sma)**2 for x in ult)/20)
    sup, inf = sma+2*desv, sma-2*desv
    pos = (precio-inf)/(sup-inf) if sup > inf else 0.5
    return {"par":nombre,"simbolo":simbolo,"precio":precio,"precios":p,
            "rsi":round(rsi_calc(p),1),"posicion":round(pos,3)}

def condicion_auto(q, direccion):
    r = rsi_calc(q); ult = q[-20:]; sma = sum(ult)/20
    desv = math.sqrt(sum((x-sma)**2 for x in ult)/20)
    sup, inf = sma+2*desv, sma-2*desv
    pos = (q[-1]-inf)/(sup-inf) if sup > inf else 0.5
    if direccion == "COMPRA": return r <= 35 and pos <= 0.15
    return r >= 65 and pos >= 0.85

def senal():
    analizados = []
    for a in ACTIVOS:
        d = analizar(a)
        if d: analizados.append(d)
        time.sleep(0.2)
    if not analizados:
        enviar("⚠️ No pude conectar ahora, reintentando en 5 minutos."); return
    ahora = datetime.datetime.now() - datetime.timedelta(hours=5)
    hora_actual = ahora.strftime("%I:%M:%S %p"); candidatos = []
    for d in analizados:
        if d["rsi"] <= 35 and d["posicion"] <= 0.15:
            confianza, casos, ganados = confianza_historica(d["precios"], "COMPRA",
                lambda q: condicion_auto(q, "COMPRA"))
            candidatos.append({**d,"direccion":"COMPRA","fuerza":confianza,"casos":casos,"ganados":ganados})
        elif d["rsi"] >= 65 and d["posicion"] >= 0.85:
            confianza, casos, ganados = confianza_historica(d["precios"], "VENTA",
                lambda q: condicion_auto(q, "VENTA"))
            candidatos.append({**d,"direccion":"VENTA","fuerza":confianza,"casos":casos,"ganados":ganados})
    if not candidatos:
        enviar(f"⏳ SIN ENTRADA - ESPERAR\n\nAnalice {len(analizados)} criptos y ninguna dio con la estrategia.\n\nAhora son: {hora_actual}\nVuelvo a analizar en 5 minutos. No entres en nada.")
        return
    candidatos.sort(key=lambda x: x["fuerza"], reverse=True)
    m = candidatos[0]; par_base = m["par"].replace(" OTC","")
    entrada = (ahora + datetime.timedelta(minutes=3)).replace(second=0,microsecond=0).strftime("%I:%M %p")
    direccion = "🟢 COMPRA - LONG 🟢" if m["direccion"]=="COMPRA" else "🔴 VENTA - SHORT 🔴"
    texto = (f"📊 SENAL NORMAL - OTC 1M\n\nPar: {m['par']}\nTipo: 🔴 OTC - En Exnova buscalo como {m['par']}\n"
             f"Direccion: {direccion}\nFuerza: {m['fuerza']}%\n"
             f"Confianza real basada en: {m['casos']} casos parecidos, gano {m['ganados']}\n\n⏰ ENTRAR A LAS: {entrada} EN PUNTO\n"
             f"Ahora son: {hora_actual}\nExpiracion: 1M - 1 MINUTO\nPrecio en Binance: {m['precio']}\n"
             f"RSI en Binance: {m['rsi']}\nCriptos que dieron: {len(candidatos)} de {len(analizados)} analizadas\n\n"
             f"🧠 POR QUE:\nNormal, sin invertir: Binance dice {m['direccion']} con RSI {m['rsi']} en zona extrema, buscando rebote.\n\n"
             f"👉 En Exnova busca {par_base} OTC a las {entrada} en punto. Velas 1M y operacion 1M.")
    enviar_con_foto(texto, m["simbolo"])

def automatico():
    time.sleep(10)
    while True:
        try: senal()
        except Exception as e: print(e, flush=True)
        time.sleep(300)

time.sleep(5)
if APP_URL:
    tg("setChatMenuButton", chat_id=int(CHAT_ID),
       menu_button={"type":"web_app","text":"📱 Abrir app","web_app":{"url":APP_URL}})
enviar("✅ Bot V33 - Aplicación completa igualita al video + señal normal. Escribe /start")
Thread(target=automatico, daemon=True).start()
escuchar()
