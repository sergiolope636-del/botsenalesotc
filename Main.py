import time,threading,requests,os
from flask import Flask,request,jsonify,render_template_string
from datetime import datetime,timedelta
TOKEN="9079752505:AAGFlAhZv8V93E3GAdk71pB7xv0Ju6zWFKo"
CHAT_ID="8105949226"
app=Flask(__name__)
ACTIVOS=[("EURUSD=X","EUR/USD OTC"),("GBPUSD=X","GBP/USD OTC"),("USDJPY=X","USD/JPY OTC"),("AUDUSD=X","AUD/USD OTC"),("USDCAD=X","USD/CAD OTC"),("USDCHF=X","USD/CHF OTC"),("NZDUSD=X","NZD/USD OTC"),("EURGBP=X","EUR/GBP OTC"),("EURJPY=X","EUR/JPY OTC"),("GBPJPY=X","GBP/JPY OTC"),("AUDJPY=X","AUD/JPY OTC"),("EURAUD=X","EUR/AUD OTC"),("GBPAUD=X","GBP/AUD OTC"),("EURCAD=X","EUR/CAD OTC"),("GBPCAD=X","GBP/CAD OTC"),("AUDCAD=X","AUD/CAD OTC"),("CHFJPY=X","CHF/JPY OTC"),("CADJPY=X","CAD/JPY OTC"),("BTC-USD","BTC/USD"),("ETH-USD","ETH/USD"),("SOL-USD","SOL/USD"),("XRP-USD","XRP/USD"),("^GSPC","S&P 500"),("^DJI","Dow Jones"),("^IXIC","Nasdaq"),("^FTSE","FTSE 100"),("GC=F","Oro"),("SI=F","Plata"),("CL=F","Petroleo"),("NG=F","Gas Natural")]
def precios(simbolo):
    url="https://query1.finance.yahoo.com/v8/finance/chart/"+simbolo+"?interval=1m&range=1d"
    r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=10).json()
    c=r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
    return [x for x in c if x]
def rsi(p,n=14):
    if len(p)<=n:
        return 50
    g=[]
    l=[]
    for i in range(1,len(p)):
        d=p[i]-p[i-1]
        g.append(max(d,0))
        l.append(max(-d,0))
    ag=sum(g[-n:])/n
    al=sum(l[-n:])/n
    if al==0:
        return 100
    return round(100-(100/(1+ag/al)),1)
def ema(p,n):
    k=2/(n+1)
    e=p[0]
    for x in p[1:]:
        e=x*k+e*(1-k)
    return e
def analizar_activo(simbolo,nombre):
    p=precios(simbolo)
    if len(p)<30:
        return None
    precio=p[-1]
    r=rsi(p)
    sma=sum(p[-20:])/20
    macd=ema(p,12)-ema(p,26)
    puntos=0
    if r<30:
        puntos+=2
    elif r>70:
        puntos-=2
    elif r<45:
        puntos+=1
    elif r>55:
        puntos-=1
    if precio>sma:
        puntos+=1
    else:
        puntos-=1
    if macd>0:
        puntos+=1
    else:
        puntos-=1
    direccion="SUBIDA" if puntos>=0 else "BAJADA"
    confianza=min(95,55+abs(puntos)*10)
    return {"simbolo":simbolo,"nombre":nombre,"precio":round(precio,5),"rsi":r,"sma":round(sma,5),"macd":round(macd,5),"direccion":direccion,"confianza":confianza} def enviar(texto):
    try:
        requests.post("https://api.telegram.org/bot"+TOKEN+"/sendMessage",data={"chat_id":CHAT_ID,"text":texto},timeout=10)
    except:
        pass
def enviar_senal(r,automatica=False):
    hora=(datetime.now()+timedelta(minutes=2)).strftime("%H:%M")
    flecha="🟢⬆️" if r["direccion"]=="SUBIDA" else "🔴⬇️"
    entrar="✅ ENTRAR" if r["confianza"]>=70 else "❌ NO ENTRAR"
    titulo="🤖 SEÑAL AUTOMÁTICA" if automatica else "🎄 SEÑAL DE LA APP 🎅"
    texto=titulo+"\n\n"+flecha+" "+r["nombre"]+"\n"
    texto+=("COMPRA SUBIDA" if r["direccion"]=="SUBIDA" else "VENTA BAJADA")+" "+str(r["confianza"])+"%\n"
    texto+=entrar+" a las "+hora+"\n\n💰 Precio: "+str(r["precio"])
    texto+="\n📊 RSI: "+str(r["rsi"])+"\n📈 SMA20: "+str(r["sma"])+"\n📉 MACD: "+str(r["macd"])
    enviar(texto)
def senales_automaticas():
    enviar("✅ Bot V29 - Analiza todos los activos\n🤖 Señales automáticas ACTIVADAS")
    while True:
        time.sleep(300)
        try:
            resultados=[]
            for simbolo,nombre in ACTIVOS:
                try:
                    r=analizar_activo(simbolo,nombre)
                    if r:
                        resultados.append(r)
                except:
                    pass
            if resultados:
                mejor=max(resultados,key=lambda x:x["confianza"])
                enviar_senal(mejor,automatica=True)
        except Exception as e:
            print(e)
threading.Thread(target=senales_automaticas,daemon=True).start() HTML="<html><head><meta name=viewport content='width=device-width,initial-scale=1'><title>Mi Trade IA</title><style>body{background:#0b1020;color:white;font-family:Arial;text-align:center;padding:15px}button{background:#1c2547;color:white;border:1px solid #445;padding:12px;margin:5px;border-radius:10px;width:44%}button.sel{background:#c0392b}.rojo{background:#e74c3c;width:92%;font-size:18px;padding:16px}</style></head><body><h1>🎄 Mi Trade IA 🎅</h1><p>Elige un activo</p><div id=lista></div><br><button class=rojo onclick=analizar()>🎄 Analizar el mercado 🎅</button><h2 id=res></h2><script>let activos=ACTIVOS_JSON,sel=activos[0];activos.forEach(a=>{let b=document.createElement('button');b.innerText=a[1];b.onclick=()=>{sel=a};document.getElementById('lista').appendChild(b)});async function analizar(){res.innerText='Analizando...';let r=await fetch('/analizar?simbolo='+encodeURIComponent(sel[0])+'&nombre='+encodeURIComponent(sel[1]));let d=await r.json();res.innerHTML=d.nombre+'<br>'+d.direccion+' '+d.confianza+'%<br>Precio: '+d.precio+'<br>RSI: '+d.rsi}</script></body></html>"
@app.route("/")
def inicio():
    import json
    return HTML.replace("ACTIVOS_JSON",json.dumps(ACTIVOS))
@app.route("/analizar")
def analizar():
    r=analizar_activo(request.args.get("simbolo"),request.args.get("nombre"))
    if not r:
        return jsonify({"error":"sin datos"}),500
    enviar_senal(r)
    return jsonify(r)
if __name__=="__main__":
    app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))
