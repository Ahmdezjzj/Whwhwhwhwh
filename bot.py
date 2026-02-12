import os
import requests
from bs4 import BeautifulSoup
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_TOKEN")

class MangaScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_chapters(self, manga_url):
        try:
            response = self.session.get(manga_url, timeout=30)
            
            if response.status_code != 200:
                return []
            
            soup = BeautifulSoup(response.content, 'html.parser')
            chapters = []
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                text = link.get_text(strip=True)
                
                if 'chapter' in href.lower():
                    if not href.startswith('http'):
                        href = manga_url.split('/manga/')[0] + href
                    
                    chapters.append({
                        'url': href,
                        'title': text
                    })
            
            # إزالة التكرار
            seen = set()
            unique = []
            for ch in chapters:
                if ch['url'] not in seen:
                    seen.add(ch['url'])
                    unique.append(ch)
            
            return unique
            
        except Exception as e:
            print(f"Error: {e}")
            return []

scraper = MangaScraper()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 بوت Lekmanga\n\n"
        "/manga <رابط>\n\n"
        "مثال:\n"
        "/manga https://lekmanga.net/manga/solo-leveling/"
    )

async def manga(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ أرسل الرابط بعد /manga")
        return
    
    url = "".join(context.args).strip()
    
    status = await update.message.reply_text("⏳ جاري البحث...")
    
    chapters = scraper.get_chapters(url)
    
    if chapters:
        msg = f"✅ {len(chapters)} فصل\n\n"
        for i, ch in enumerate(chapters[:15], 1):
            msg += f"{i}. {ch['title'][:40]}\n"
        await status.edit_text(msg)
    else:
        await status.edit_text("❌ لم يتم العثور على فصول")

def main():
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("manga", manga))
    print("🤖 Bot is running!")
    application.run_polling()

if __name__ == "__main__":
    main()
