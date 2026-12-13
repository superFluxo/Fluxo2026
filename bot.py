import os
import logging
from aiohttp import web
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("fluxo-bot")

TOKEN = os.environ["TG_BOT_TOKEN"]
BASE_URL = os.environ["WEBAPP_BASE_URL"].rstrip("/")
PORT = int(os.environ.get("PORT", "8080"))

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>Итоги 2026</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  min-height: 100vh; display: grid; place-items: center;
  background: #0d0d12; color: #f2f2f2; padding: 16px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}
.card {
  position: relative; width: 100%; max-width: 420px;
  border-radius: 24px; padding: 24px;
  background: linear-gradient(160deg, #14141c 0%, #0a0a10 100%);
  border: 1px solid rgba(255,255,255,0.08);
  overflow: hidden; animation: fade .5s ease;
}
.glow {
  position: absolute; inset: -40% -20% auto; height: 240px;
  background: radial-gradient(circle, #6e4bff66 0%, transparent 70%);
  filter: blur(40px); pointer-events: none;
}
header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 20px; position: relative; }
.brand { font-size: 14px; letter-spacing: .18em; text-transform: uppercase; color: #8b7bff; font-weight: 600; }
.year { font-size: 28px; font-weight: 800; opacity: .9; }
.who { font-size: 22px; font-weight: 700; margin-bottom: 20px; position: relative; word-break: break-all; }
.stats { display: grid; gap: 10px; position: relative; }
.row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 12px 14px; border-radius: 14px; background: rgba(255,255,255,.04);
  opacity: 0; transform: translateY(8px); animation: rise .4s ease forwards;
}
.label { font-size: 13px; opacity: .65; }
.value { font-size: 16px; font-weight: 700; color: #c9beff; }
.footer { margin-top: 20px; font-size: 11px; opacity: .4; line-height: 1.4; position: relative; }
@keyframes rise { to { opacity: 1; transform: translateY(0); } }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
</style>
</head>
<body>
<div class="card">
  <div class="glow"></div>
  <header><span class="brand">FluxoGram</span><span class="year">2026</span></header>
  <div class="who" id="who">@…</div>
  <div class="stats" id="stats"></div>
  <div class="footer">Сгенерировано локально. К FluxoGram отношения не имеет.</div>
</div>
<script>
const tg = window.Telegram?.WebApp;
tg?.ready(); tg?.expand();
const params = new URLSearchParams(window.location.search);
const username = (params.get("u") || tg?.initDataUnsafe?.user?.username || "guest").replace(/^@/, "");
document.getElementById("who").textContent = "@" + username;

function hashSeed(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
  return h >>> 0;
}
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(hashSeed(username.toLowerCase()));
const randInt = (a, b) => Math.floor(rnd() * (b - a + 1)) + a;
const pick = (arr) => arr[Math.floor(rnd() * arr.length)];

const stats = [
  ["Сообщений отправлено", randInt(1200, 98000).toLocaleString("ru-RU")],
  ["Часов в сети", randInt(40, 1400).toLocaleString("ru-RU")],
  ["Стикеров получено", randInt(0, 5000).toLocaleString("ru-RU")],
  ["Самый активный час", String(randInt(0, 23)).padStart(2, "0") + ":00"],
  ["Любимый эмодзи", pick(["🔥","😂","💀","👀","🚀","🧠"])],
  ["Ночных сообщений", randInt(1, 80) + "%"],
  ["Слово года", pick(["ок","да","нет","потом","щас","хм"])],
  ["Забытых чатов", randInt(3, 90)],
];
const box = document.getElementById("stats");
stats.forEach(([label, value], i) => {
  const row = document.createElement("div");
  row.className = "row";
  row.style.animationDelay = (0.05 * i) + "s";
  row.innerHTML = '<span class="label">' + label + '</span><span class="value">' + value + '</span>';
  box.appendChild(row);
});
</script>
</body>
</html>
"""


async def index(_req: web.Request) -> web.Response:
    return web.Response(text=INDEX_HTML, content_type="text/html", charset="utf-8")


async def health(_req: web.Request) -> web.Response:
    return web.Response(text="ok")


async def start(update: Update, _ctx: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    username = user.username or user.full_name or f"id{user.id}"
    url = f"{BASE_URL}/?u={username}"
    kb = InlineKeyboardMarkup(
        [[InlineKeyboardButton("Открыть итоги 2026", web_app=WebAppInfo(url=url))]]
    )
    await update.message.reply_text(
        f"Привет, @{username}. Жми кнопку — соберу итоги 2026.",
        reply_markup=kb,
    )


async def echo(update: Update, _ctx: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Открой мини-приложение командой /start.")


async def serve() -> None:
    app = web.Application()
    app.router.add_get("/", index)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    log.info("http server on :%s", PORT)


async def post_init(app: Application) -> None:
    app.create_task(serve())


def main() -> None:
    app = Application.builder().token(TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    app.run_polling()


if __name__ == "__main__":
    main()
