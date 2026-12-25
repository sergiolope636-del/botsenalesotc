import os, time, threading, requests
from flask import Flask, request, jsonify

app = Flask(__name__)
TOKEN = os.environ.get("TELEGRAM_TOKEN", "PON_TU_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "PON_TU_CHAT_ID")
AUTO = {"on": False}

# simbolo: (nombre, categoria)  -  los de antes + los nuevos
ACTIVOS = {
 # OTC (los de antes)
 "EURUSD=X":("EUR/USD OTC","OTC"),"GBPUSD=X":("GBP/USD OTC","OTC"),
 "USDJPY=X":("USD/JPY OTC","OTC"),"AUDUSD=X":("AUD/USD OTC","OTC"),
 "USDCAD=X":("USD/CAD OTC","OTC"),"USDCHF=X":("USD/CHF OTC","OTC"),
 "NZDUSD=X":("NZD/USD OTC","OTC"),"EURGBP=X":("EUR/GBP OTC","OTC"),
 "EURJPY=X":("EUR/JPY OTC","OTC"),"GBPJPY=X":("GBP/JPY OTC","OTC"),
 "AUDJPY=X":("AUD/JPY OTC","OTC"),"EURAUD=X":("EUR/AUD OTC","OTC"),
 "GBPAUD=X":("GBP/AUD OTC","OTC"),"EURCAD=X":("EUR/CAD OTC","OTC"),
 "GBPCAD=X":("GBP/CAD OTC","OTC"),"AUDCAD=X":("AUD/CAD OTC","OTC"),
 "CHFJPY=X":("CHF/JPY OTC","OTC"),"CADJPY=X":("CAD/JPY OTC","OTC"),
 # OTC nuevos
 "EURCHF=X":("EUR/CHF OTC","OTC"),"GBPCHF=X":("GBP/CHF OTC","OTC"),
 "NZDJPY=X":("NZD/JPY OTC","OTC"),"USDMXN=X":("USD/MXN OTC","OTC"),
 "USDBRL=X":("USD/BRL OTC","OTC"),
 # Cripto (los de antes)
 "BTC-USD":("BTC/USD","Cripto"),"ETH-USD":("ETH/USD","Cripto"),
 "SOL-USD":("SOL/USD","Cripto"),"XRP-USD":("XRP/USD","Cripto"),
 # Cripto nuevos
 "RENDER-USD":("RENDER/USD","Cripto"),"PEPE-USD":("PEPE/USD","Cripto"),
 "FET-USD":("FET/USD","Cripto"),"DOGE-USD":("DOGE/USD","Cripto"),
 "ADA-USD":("ADA/USD","Cripto"),"BNB-USD":("BNB/USD","Cripto"),
 "LTC-USD":("LTC/USD","Cripto"),"LINK-USD":("LINK/USD","Cripto"),
 "AVAX-USD":("AVAX/USD","Cripto"),"DOT-USD":("DOT/USD","Cripto"),
 "NEAR-USD":("NEAR/USD","Cripto"),"UNI-USD":("UNI/USD","Cripto"),
 "ARB-USD":("ARB/USD","Cripto"),"OP-USD":("OP/USD","Cripto"),
 "INJ-USD":("INJ/USD","Cripto"),"SUI-USD":("SUI/USD","Cripto"),
 "APT-USD":("APT/USD","Cripto"),"TIA-USD":("TIA/USD","Cripto"),
 "SEI-USD":("SEI/USD","Cripto"),"WLD-USD":("WLD/USD","Cripto"),
 "ATOM-USD":("ATOM/USD","Cripto"),"FIL-USD":("FIL/USD","Cripto"),
 "ICP-USD":("ICP/USD","Cripto"),"HBAR-USD":("HBAR/USD","Cripto"),
 "ETC-USD":("ETC/USD","Cripto"),"XLM-USD":("XLM/USD","Cripto"),
 "BCH-USD":("BCH/USD","Cripto"),"TRX-USD":("TRX/USD","Cripto"),
 "SHIB-USD":("SHIB/USD","Cripto"),"FLOKI-USD":("FLOKI/USD","Cripto"),
 "BONK-USD":("BONK/USD","Cripto"),"WIF-USD":("WIF/USD","Cripto"),
 # Indices (los de antes)
 "^GSPC":("S&P 500","Indices"),"^IXIC":("NASDAQ","Indices"),
 "^DJI":("Dow Jones","Indices"),"^GDAXI":("DAX","Indices"),
 "^FTSE":("FTSE 100","Indices"),
 # Indices nuevos
 "^N225":("Nikkei 225","Indices"),"^HSI":("Hang Seng","Indices"),
 "^FCHI":("CAC 40","Indices"),"^STOXX50E":("Euro Stoxx 50","Indices"),
 "^IBEX":("IBEX 35","Indices"),"^AXJO":("ASX 200","Indices"),
 "^RUT":("Russell 2000","Indices"),
 # Materias (las de antes)
 "GC=F":("Oro","Materias"),"SI=F":("Plata","Materias"),
 "CL=F":("Petroleo","Materias"),"NG=F":("Gas Natural","Materias"),
 # Materias nuevas
 "HG=F":("Cobre","Materias"),"PL=F":("Platino","Materias"),
 "PA=F":("Paladio","Materias"),"KC=F":("Cafe","Materias"),
 "CC=F":("Cacao","Materias"),"SB=F":("Azucar","Materias"),
 "ZC=F":("Maiz","Materias"),"ZW=F":("Trigo","Materias"),
 "ZS=F":("Soja","Materias"),"CT=F":("Algodon","Materias"),
}

def precios(simbolo):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{simbolo}?interval=1m&range=1d"
    r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=10)
    d = r.json()["chart"]["result"][0]
    c = d["indicators"]["quote"][0]["close"]
    return [x for x in c if x is not None]

def ema(v, n):
    k = 2/(n+1); e = v[0]
    for x in v[1:]: e = x*k + e*(1-k)
    return e

def rsi(v, n=14):
    if len(v) <= n: return 50
    g = l = 0
    for i in range(-n, 0):
        dif = v[i]-v[i-1]
        if dif > 0: g += dif
        else: l -= dif
    if l == 0: return 100
    return 100 - 100/(1 + (g/n)/(l/n))

def analizar(simbolo, estrategia="Tendencia"):
    v = precios(simbolo)
    if len(v) < 30: raise ValueError("sin datos")
    precio, e9, e21, r = v[-1], ema(v,9), ema(v,21), rsi(v)
    if estrategia == "Impulso":
        sube = v[-1] > v[-5]; conf = 60 + min(35, abs(v[-1]/v[-5]-1)*5000)
    elif estrategia == "Rebote":
        sube = r < 35; conf = 60 + abs(r-50)*0.7
        if 35 <= r <= 65: sube = e9 > e21
    elif estrategia == "Ruptura":
        sube = precio >= max(v[-20:-1]); conf = 70 if sube or precio <= min(v[-20:-1]) else 55
    else:
        sube = e9 > e21; conf = 60 + min(35, abs(e9/e21-1)*8000)
    return {"activo":ACTIVOS[simbolo][0],"simbolo":simbolo,
            "direccion":"CALL" if sube else "PUT","precio":precio,
            "rsi":round(r,1),"confianza":round(min(conf,97)),
            "estrategia":estrategia}

def enviar_telegram(texto):
    if "PON_TU" in TOKEN: return
    requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id":CHAT_ID,"text":texto}, timeout=10)

def auto_loop():
    while True:
        time.sleep(300)
        if not AUTO["on"]: continue
        mejor = None
        for s in ACTIVOS:
            try:
                a = analizar(s)
                if not mejor or a["confianza"] > mejor["confianza"]: mejor = a
            except Exception: pass
        if mejor:
            enviar_telegram(f"SENAL {mejor['activo']}\n{mejor['direccion']} "
                            f"Confianza {mejor['confianza']}%\nRSI {mejor['rsi']}")

threading.Thread(target=auto_loop, daemon=True).start()

@app.route("/analizar", methods=["POST"])
def ruta_analizar():
    d = request.get_json(force=True)
    try:
        a = analizar(d["simbolo"], d.get("estrategia","Tendencia"))
        a["vencimiento"] = d.get("vencimiento","1 min")
        return jsonify(a)
    except Exception as e:
        return jsonify({"error":str(e)}), 400

@app.route("/auto", methods=["POST"])
def ruta_auto():
    AUTO["on"] = bool(request.get_json(force=True).get("on"))
    return jsonify(AUTO)

@app.route("/")
def inicio():
    return PAGINA.replace("__ACTIVOS__", str(
        [{"s":s,"n":n,"c":c} for s,(n,c) in ACTIVOS.items()]))

PAGINA = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mi Trade IA</title><style>
body{background:#0b1220;color:#fff;font-family:Arial;margin:0;padding:16px}
h1{text-align:center}.stats{display:flex;gap:8px}
.stats div{flex:1;background:#16213a;border-radius:12px;padding:12px;text-align:center}
.tabs{display:flex;gap:6px;margin:14px 0}.tabs button{flex:1;padding:10px;border:0;border-radius:20px}
.tabs .on{background:#e11d48;color:#fff}
input{width:100%;padding:12px;border-radius:10px;border:0;box-sizing:border-box}
.lista{max-height:300px;overflow:auto;margin:10px 0}
.lista button{display:block;width:100%;text-align:left;padding:13px;margin:5px 0;
background:#16213a;color:#fff;border:0;border-radius:10px}
.lista button.on{background:#e11d48}
.estr{display:flex;gap:6px}.estr button{flex:1;padding:10px;border:0;border-radius:10px}
.estr .on{background:#2563eb;color:#fff}
#analizar{width:100%;padding:16px;background:#e11d48;color:#fff;border:0;
border-radius:12px;font-size:18px;margin-top:14px}
#resultado{background:#16213a;border-radius:12px;padding:16px;margin-top:14px;text-align:center}
.nieve{position:fixed;top:-10px;color:#fff;animation:cae linear infinite;pointer-events:none}
@keyframes cae{to{transform:translateY(110vh)}}
</style></head><body>
<h1>Mi Trade IA</h1>
<div class="stats"><div>Positivas<br><b id="pos">0</b></div>
<div>Negativas<br><b id="neg">0</b></div><div>% Acierto<br><b id="pct">0%</b></div></div>
<div class="tabs" id="tabs"></div>
<input id="buscar" placeholder="Buscar activo...">
<div class="lista" id="lista"></div>
<label>Vencimiento: <b id="vtxt">1 min</b></label>
<input type="range" id="venc" min="0" max="5" value="2">
<div class="estr" id="estr"></div>
<button id="analizar">Analizar el mercado</button>
<label style="display:block;margin-top:14px">
<input type="checkbox" id="auto" style="width:auto">
 Senales automaticas cada 5 min a Telegram</label>
<div id="resultado">Escoge un activo y analiza</div>
<script>
const ACTIVOS=__ACTIVOS__;let cat="OTC",sel=ACTIVOS[0].s,est="Tendencia";
const VEN=["15s","30s","1 min","2 min","5 min","15 min"];
for(let i=0;i<40;i++){let n=document.createElement("div");n.className="nieve";
n.textContent="❄";n.style.left=Math.random()*100+"vw";
n.style.animationDuration=5+Math.random()*6+"s";document.body.appendChild(n)}
function pintarTabs(){tabs.innerHTML=["OTC","Cripto","Indices","Materias"].map(c=>
`<button class="${c==cat?'on':''}" onclick="cat='${c}';pintar()">${c}</button>`).join("")}
function pintar(){pintarTabs();let q=buscar.value.toLowerCase();
lista.innerHTML=ACTIVOS.filter(a=>a.c==cat&&a.n.toLowerCase().includes(q)).map(a=>
`<button class="${a.s==sel?'on':''}" onclick="sel='${a.s}';pintar()">${a.n}</button>`).join("");
estr.innerHTML=["Tendencia","Impulso","Rebote","Ruptura"].map(e=>
`<button class="${e==est?'on':''}" onclick="est='${e}';pintar()">${e}</button>`).join("")}
buscar.oninput=pintar;venc.oninput=()=>vtxt.textContent=VEN[venc.value];
auto.onchange=()=>fetch("/auto",{method:"POST",headers:{"Content-Type":"application/json"},
body:JSON.stringify({on:auto.checked})});
analizar.onclick=async()=>{resultado.textContent="Analizando...";
let r=await fetch("/analizar",{method:"POST",headers:{"Content-Type":"application/json"},
body:JSON.stringify({simbolo:sel,estrategia:est,vencimiento:VEN[venc.value]})});
let d=await r.json();
resultado.innerHTML=d.error?"Error: "+d.error:
`<h2>${d.activo}</h2><h1 style="color:${d.direccion=='CALL'?'#22c55e':'#ef4444'}">
${d.direccion=='CALL'?'⬆ CALL':'⬇ PUT'}</h1>
Confianza ${d.confianza}% | RSI ${d.rsi}<br>
Estrategia ${d.estrategia} | Vencimiento ${d.vencimiento}`};
pintar();
</script></body></html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
