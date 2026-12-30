FOTO_MENU = "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?w=800"
FOTO_AZUL = "https://images.unsplash.com/photo-1590283603385-17ffb3a7f29f?w=800"

def enviar_foto(chat, foto, texto, botones):
    r = tg("sendPhoto", chat_id=chat, photo=foto, caption=texto,
           reply_markup={"inline_keyboard": botones})
    if not r.get("ok"):
        enviar(texto, chat, botones)

def menu(chat):
    texto = (
        "🏠 Menú principal\n\n"
        "✅ Trend\n"
        "Indicador de tendencia\n\n"
        "✅ Quantum\n"
        "Forex · Tendencia, RSI y volatilidad con cotizaciones reales\n\n"
        "✅ Pulse\n"
        "Cripto · Solo cuando coinciden tres algoritmos\n\n"
        "✅ Wall Street\n"
        "Acciones e índices · Consenso confirmado en gráfico de 5 min\n\n"
        "✅ EXPOPRIME\n"
        "Todos los mercados · Todas las verificaciones, solo indicadores fuertes\n\n"
        "Elige un indicador:"
    )
    enviar_foto(chat, FOTO_MENU, texto, [
        [btn("✅ Trend","modo:trend")],
        [btn("✅ Quantum","modo:quantum")],
        [btn("✅ Pulse","modo:pulse")],
        [btn("✅ Wall Street","modo:wall")],
        [btn("✅ EXPOPRIME","modo:expo")],
    ])

def pedir_mercado(chat):
    enviar_foto(chat, FOTO_AZUL, "🔵 Elige un mercado", [
        [btn("OTC (24/7)","mercado:OTC")],
        [btn("Mercado real","mercado:Real")],
        [btn("⬅️ Atrás","menu")],
    ])

def pedir_activo(chat):
    e = estado[chat]; lista = MODOS[e["modo"]][1]; pag = e.get("pagina",0)
    trozo = lista[pag*8:(pag+1)*8]
    botones = [[btn(n, f"activo:{pag*8+i}")] for i,(n,_) in enumerate(trozo)]
    nav = []
    if pag > 0: nav.append(btn("⬅️ Anterior","pag:-1"))
    if (pag+1)*8 < len(lista): nav.append(btn("Siguiente ➡️","pag:1"))
    if nav: botones.append(nav)
    botones.append([btn("⬅️ Atrás","atras_mercado")])
    enviar_foto(chat, FOTO_AZUL, "🔵 Elige un activo", botones)
