import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import asyncio
import os

# 🗂️ Manejo de suscriptores
def cargar_suscriptores():
    if not os.path.exists("suscriptores.txt"):
        return set()
    with open("suscriptores.txt", "r") as f:
        return set(int(line.strip()) for line in f if line.strip().isdigit())

def guardar_suscriptores():
    with open("suscriptores.txt", "w") as f:
        for chat_id in suscriptores:
            f.write(f"{chat_id}\n")

suscriptores = cargar_suscriptores()
ultimo_sismo = None

# 🌍 Obtener último sismo desde FUNVISIS
def obtener_ultimo_sismo():
    url = "http://www.funvisis.gob.ve/index.php"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")
    contenedor = soup.find("div", class_="moduletable")
    if not contenedor:
        return None
    texto = contenedor.get_text(strip=True)
    return texto if texto else None

# ✅ Comando /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in suscriptores:
        suscriptores.add(chat_id)
        guardar_suscriptores()
        await update.message.reply_text("✅ Te has suscrito a las alertas sísmicas de FUNVISIS.")
    else:
        await update.message.reply_text("Ya estás suscrito a las alertas sísmicas.")

# 📎 Comando /ultimo
async def ultimo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global ultimo_sismo
    if ultimo_sismo:
        await update.message.reply_text(f"🌍 Último sismo registrado:\n\n{ultimo_sismo}")
    else:
        await update.message.reply_text("No se ha detectado ningún sismo aún.")

# 🔁 Verificar nuevos sismos cada 1 minuto
async def verificar_sismos(application):
    global ultimo_sismo
    while True:
        nuevo = obtener_ultimo_sismo()
        if nuevo and nuevo != ultimo_sismo:
            ultimo_sismo = nuevo
            for chat_id in suscriptores:
                await application.bot.send_message(chat_id=chat_id, text=f"🌍 Nuevo sismo registrado:\n\n{nuevo}")
        await asyncio.sleep(60)  # ⏱️ Verifica cada 1 minuto

# 🚀 Ejecutar bot
async def main():
    TOKEN = "TU_TOKEN_DE_TELEGRAM"
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ultimo", ultimo))
    asyncio.create_task(verificar_sismos(app))
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
