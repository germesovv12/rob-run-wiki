"""HelperRobRunBot — ROB RUN-only reference bot. Python 3.10+"""
import os, logging
from urllib.parse import quote_plus
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://germesovv12.github.io/rob-run-wiki/").strip()
WIKI_URL = "https://robrunwiki.net/ru/"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("HelperRobRunBot")

def site_url(q: str | None = None, page: str | None = None) -> str:
    base = WEBAPP_URL.rstrip("/") + "/"
    args=[]
    if q: args.append("q=" + quote_plus(q))
    if page: args.append("page=" + quote_plus(page))
    return base + ("?" + "&".join(args) if args else "")

def menu_keyboard():
    return InlineKeyboardMarkup([
      [InlineKeyboardButton("🔫 Оружие", callback_data="weapons"), InlineKeyboardButton("🛡 Экипировка", callback_data="gear")],
      [InlineKeyboardButton("🏠 Базы", callback_data="base"), InlineKeyboardButton("📖 Гайды", callback_data="guides")],
      [InlineKeyboardButton("🔎 Поиск на сайте", web_app=WebAppInfo(url=site_url()))],
      [InlineKeyboardButton("🌐 ROB RUN Wiki — источник", url=WIKI_URL)]
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
      "👋 Привет! Я HelperRobRunBot — справочник именно по ROB RUN от Kefir.\n\n"
      "Выбирай каталог ниже или отправь название предмета/места. Я помогу найти оружие, экипировку, базы, декодеры и ограбления.\n\n"
      "Команды: /weapons /gear /base /guides /search запрос /help",
      reply_markup=menu_keyboard())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
      "Как пользоваться ботом:\n"
      "• Нажми каталог в меню — получишь краткую справку и кнопку открытия нужного раздела сайта.\n"
      "• /search ювелирный магазин — откроет поиск по запросу.\n"
      "• /weapons — оружие; /gear — броня и сумки; /base — дома, заборы и декодеры; /guides — ограбления и инструкции.\n\n"
      "Данные сверяются с ROB RUN Wiki (robrunwiki.net), независимой фанатской вики. Числа могут измениться после патча; в игре проверяй текущие подсказки и цены.", reply_markup=menu_keyboard())

CATALOGS={
"weapons":("🔫 ОРУЖИЕ ROB RUN", "Каталог включает 17 базовых моделей и варианты Mk1–Mk3: пистолеты, ПП, дробовики и штурмовые винтовки. В карточках сайта указаны тип, урон, стоимость разблокировки и цена покупки. Отдельно можно открыть четыре ветки исследования, которые ты прислал скриншотами. Выбери модель в каталоге, чтобы посмотреть её карточку; значения сверяй с текущим экраном «Поставки» и Чёрного рынка.","weapons"),
"gear":("🛡 ЭКИПИРОВКА ROB RUN", "В каталоге собраны лёгкий, средний, штурмовой и тяжёлый бронежилеты, Бастион, стальные пластины, спортивные сумки и универсальные подсумки. Броня показывает число защитных сегментов, пластина используется для восстановления сегментов, сумки увеличивают ряды инвентаря, а подсумки — быстрые карманы. Открой карточку предмета, чтобы увидеть цену покупки и разблокировки. Учитывай, что часть разблокировок требует прогресса и срока.","gear"),
"base":("🏠 БАЗЫ И ДЕКОДЕРЫ ROB RUN", "В базе справочника есть Trailer (уровень I), Small House (уровень II), Mansion (уровень III), гаражи, склад, Workshop, Grow Room и Chemical Laboratory. Отдельно указаны Mesh Fence, Metal Fence и Concrete Fence. Uncommon Decoder снимает 1 очко защиты, Epic — 3, Legendary — 5; предохранители добавляют очки к защите. Каждое здание и каждый забор имеют свою систему безопасности, поэтому взлом ворот не открывает автоматически дом и остальные постройки. В разделе сайта есть минимальное число декодеров без предохранителей и максимальное при заполненных слотах.","base"),
"guides":("📖 ГАЙДЫ И ОГРАБЛЕНИЯ ROB RUN", "В каталоге есть банк, ювелирные магазины, полиция, Grand Hotel, Strip Club, заправки, аптеки, магазины электроники и оружия, кафе, дома и другие цели Looty Bay. В каждом гайде есть подготовка, инструменты, последовательность действий и ориентир по добыче. Суммы и содержимое могут меняться, поэтому не считай случайный лут гарантированным. Используй поиск по названию места, чтобы быстро открыть нужную инструкцию.","guides")
}

async def catalog(update: Update, key: str, via_callback=False):
    title, body, page = CATALOGS[key]
    url=site_url(page=page)
    kb=InlineKeyboardMarkup([[InlineKeyboardButton("📚 Открыть каталог на сайте", web_app=WebAppInfo(url=url))], [InlineKeyboardButton("⬅️ Главное меню", callback_data="menu")]])
    if via_callback:
        q=update.callback_query
        await q.answer()
        await q.message.reply_text(title+"\n\n"+body, reply_markup=kb)
    else:
        await update.effective_message.reply_text(title+"\n\n"+body, reply_markup=kb)

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q=update.callback_query
    await q.answer()
    if q.data=="menu":
        await q.message.reply_text("Главное меню HelperRobRunBot:", reply_markup=menu_keyboard())
    elif q.data in CATALOGS:
        await catalog(update,q.data,True)

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query=" ".join(context.args).strip()
    if not query:
        await update.effective_message.reply_text("Напиши запрос после команды. Например: /search ювелирный магазин")
        return
    url=site_url(q=query)
    await update.effective_message.reply_text(f"🔎 Поиск по ROB RUN: «{query}»", reply_markup=InlineKeyboardMarkup([
      [InlineKeyboardButton("Открыть найденное в ROB RUN WIKI", web_app=WebAppInfo(url=url))],
      [InlineKeyboardButton("Открыть ROB RUN Wiki", url=WIKI_URL)]
    ]))

async def text_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text=(update.effective_message.text or "").strip()
    if not text: return
    low=text.lower()
    if any(k in low for k in ("оруж", "пистолет", "дробов", "винтов", "пулем", "пп ")):
        await catalog(update,"weapons"); return
    if any(k in low for k in ("брон", "экип", "сумк", "подсум", "пластин")):
        await catalog(update,"gear"); return
    if any(k in low for k in ("баз", "декод", "забор", "ворот", "лаборатор", "grow room", "дом уровень")):
        await catalog(update,"base"); return
    if any(k in low for k in ("магазин", "банк", "ограб", "аптек", "отел", "ювелир", "кафе", "заправ", "гайд")):
        await catalog(update,"guides"); return
    await update.effective_message.reply_text(f"Ищу «{text}» в справочнике ROB RUN:", reply_markup=InlineKeyboardMarkup([
      [InlineKeyboardButton("🔎 Открыть поиск", web_app=WebAppInfo(url=site_url(q=text)))],
      [InlineKeyboardButton("📚 Все каталоги", callback_data="menu")]
    ]))

def main():
    if not BOT_TOKEN: raise RuntimeError("Не задан BOT_TOKEN. Добавь токен в переменные окружения хостинга.")
    if not WEBAPP_URL.startswith("https://"): raise RuntimeError("WEBAPP_URL должен начинаться с https://")
    app=Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",start)); app.add_handler(CommandHandler("help",help_command))
    async def weapons_cmd(u,c): await catalog(u,"weapons")
    async def gear_cmd(u,c): await catalog(u,"gear")
    async def base_cmd(u,c): await catalog(u,"base")
    async def guides_cmd(u,c): await catalog(u,"guides")
    app.add_handler(CommandHandler("weapons",weapons_cmd))
    app.add_handler(CommandHandler("gear",gear_cmd))
    app.add_handler(CommandHandler("base",base_cmd))
    app.add_handler(CommandHandler("guides",guides_cmd))
    app.add_handler(CommandHandler("search",search_command)); app.add_handler(CallbackQueryHandler(menu_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,text_search))
    log.info("HelperRobRunBot started; site=%s",WEBAPP_URL)
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__=="__main__": main()
