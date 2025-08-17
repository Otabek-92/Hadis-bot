import os
import requests
from bs4 import BeautifulSoup
from translate import Translator
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("TOKEN")

def translate_text(text, src_lang='uz', dest_lang='en'):
    try:
        return Translator().translate(text, src=src_lang, dest=dest_lang).text
    except:
        return text

def search_hadith(query):
    eng_query = translate_text(query, 'uz', 'en')
    url = f"https://sunnah.com/search/hadith?q={eng_query}"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        hadith = soup.find("div", class_="hadith_container")
        
        if not hadith:
            return "❌ Hadis topilmadi."
            
        eng_text = hadith.find("div", class_="text_details").get_text(strip=True)
        reference = hadith.find("span", class_="book_reference").get_text(strip=True)
        link = "https://sunnah.com" + hadith.find("a")["href"]
        
        uz_text = translate_text(eng_text, 'en', 'uz')
        return f"📖 {uz_text}\n\n🔹 Manba: {reference}\n🌐 {link}"
        
    except Exception as e:
        return f"❌ Xatolik: {e}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Assalomu alaykum! 🌿\nO'zbekcha so'z yuboring: `Ilm`, `Namoz`, `Iymon`")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    result = search_hadith(query)
    await update.message.reply_text(result)

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT, handle_message))
    app.run_polling()
