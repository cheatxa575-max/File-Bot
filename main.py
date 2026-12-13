import os
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

FORCE_CHANNEL = os.getenv("FORCE_CHANNEL")
CHANNEL_LINK = os.getenv("CHANNEL_LINK")
FEEDBACK_LINK = os.getenv("FEEDBACK_LINK")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")


# 🎁 FREE Server Files
FREE_FILES = {
    "BGMI": "BQACAgUAAxkBAAIBEGseQ3z6d0SRyPiM_ddY8dsCyP7_AAKtIQACSO7pVHbiYyr9NLKLPQQ",
    "BGMI_AIR": "BQACAgUAAxkBAAIBEmseRIpIpoUlVAErnZGQhLjn7-XyAAKsIQACSO7pVKz-XN5BVgokPQQ",
}

# 💎 PAID Server Files (VIP CORE)
PAID_FILES = {
    "BGMI": "PASTE_BGMI_PAID_FILE_ID_HERE",  # ← apni paid BGMI file ID daalo
    "BGMI_AIR": "BQACAgUAAxkBAAIBEmseRIpIpoUlVAErnZGQhLjn7-XyAAKsIQACSO7pVKz-XN5BVgokPQQ",  # same as free
}


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ---------------- MEMBERSHIP CHECK ----------------
async def is_member(user_id, context):
    if not FORCE_CHANNEL:
        return True
    try:
        member = await context.bot.get_chat_member(
            chat_id=FORCE_CHANNEL, user_id=user_id
        )
        if member.status in ('creator', 'administrator', 'member'):
            return True
        if member.status == 'restricted' and getattr(member, 'is_member', False):
            return True
        return False
    except Exception as e:
        logger.error(f"Error checking member for {user_id}: {e}")
        return True


# ---------------- KEYBOARDS ----------------
def game_menu():
    kb = [
        [InlineKeyboardButton("BGMI", callback_data="game:BGMI")],
        [InlineKeyboardButton("BGMI AIR", callback_data="game:BGMI_AIR")],
        [InlineKeyboardButton("PUBG GLOBAL", callback_data="game:PUBG_GLOBAL")],
        [InlineKeyboardButton("BGMI KR", callback_data="game:BGMI_KR")]
    ]
    return InlineKeyboardMarkup(kb)


def join_menu():
    kb = [
        [InlineKeyboardButton("📢 Follow Channel", url=CHANNEL_LINK)],
        [InlineKeyboardButton("💬 Feedback Channel", url=FEEDBACK_LINK)],
        [InlineKeyboardButton("✅ Verify Join", callback_data="verify_join")]
    ]
    return InlineKeyboardMarkup(kb)


# ---------------- /start ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if await is_member(user_id, context):
        await update.message.reply_text(
            "👋 Welcome! Select a game:", reply_markup=game_menu()
        )
    else:
        await update.message.reply_text(
            "⚠️ Bot use karne ke liye pehle hamara channel follow karein!",
            reply_markup=join_menu()
        )


# ---------------- /id ----------------
async def get_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"🆔 Your Telegram ID: `{update.effective_user.id}`",
        parse_mode="Markdown"
    )


# ---------------- BUTTON HANDLER ----------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    # 🔒 Membership gate
    if data.startswith(("game:", "free:", "paid:")):
        if not await is_member(user_id, context):
            await query.answer(
                "⚠️ Pehle channel join karein! /start bhejein.",
                show_alert=True
            )
            return

    # ---- VERIFY JOIN ----
    if data == "verify_join":
        if await is_member(user_id, context):
            await query.answer("✅ Verified!")
            await query.edit_message_text(
                "✅ Verified! Select a game:", reply_markup=game_menu()
            )
        else:
            await query.answer(
                "❌ Aapne abhi tak channel join nahi kiya hai!",
                show_alert=True
            )
        return

    # ---- GAME SELECTED ----
    if data.startswith("game:"):
        await query.answer()
        game = data.split(":")[1]
        kb = [
            [InlineKeyboardButton("💎 Paid Server (VIP CORE)", callback_data=f"paid:{game}")],
            [InlineKeyboardButton("🎁 Public Server (FREE CORE)", callback_data=f"free:{game}")],
            [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
        ]
        await query.edit_message_text(
            f"🎮 Selected: *{game}*\n\nChoose server type:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb)
        )
        return

    # ---- FREE FILE ----
    if data.startswith("free:"):
        await query.answer("⏳ File bhej raha hai...")
        game = data.split(":")[1]

        file_id = FREE_FILES.get(game)
        if not file_id or file_id.startswith("PASTE_"):
            await query.edit_message_text(
                f"❌ *{game}* ke liye FREE file abhi set nahi hai.\nAdmin se contact karein.",
                parse_mode="Markdown"
            )
            return

        try:
            await context.bot.send_document(
                chat_id=user_id,
                document=file_id,
                caption=f"🎁 Here is your FREE file for *{game}*!",
                parse_mode="Markdown"
            )
            await query.edit_message_text(
                f"✅ Free file sent for *{game}*.",
                parse_mode="Markdown"
            )

            if ADMIN_USERNAME:
                key_kb = [[
                    InlineKeyboardButton(
                        "🔑 Get Key (DM Admin)",
                        url=f"https://t.me/{ADMIN_USERNAME}"
                    )
                ]]
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔑 *Key lene ke liye neeche wale button par click karke Admin ko DM karein.*",
                    reply_markup=InlineKeyboardMarkup(key_kb),
                    parse_mode="Markdown"
                )
        except Exception as e:
            logger.error(f"free send_document failed for {user_id}: {e}")
            await query.edit_message_text(
                f"❌ Free file bhejne mein error: `{str(e)[:150]}`",
                parse_mode="Markdown"
            )
        return

    # ---- PAID FILE ----
    if data.startswith("paid:"):
        await query.answer("💎 VIP file bhej raha hai...")
        game = data.split(":")[1]

        file_id = PAID_FILES.get(game)

        # Agar paid file available nahi → admin se contact button
        if not file_id or file_id.startswith("PASTE_"):
            kb = []
            if ADMIN_USERNAME:
                kb.append([InlineKeyboardButton(
                    "💬 Buy VIP (DM Admin)",
                    url=f"https://t.me/{ADMIN_USERNAME}"
                )])
            await query.edit_message_text(
                f"💎 *Paid Server (VIP CORE) for {game}*\n\n"
                f"VIP access aur paid file ke liye Admin se contact karein.",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(kb) if kb else None
            )
            return

        # Paid file available → bhejo
        try:
            await context.bot.send_document(
                chat_id=user_id,
                document=file_id,
                caption=f"💎 Here is your VIP CORE file for *{game}*!",
                parse_mode="Markdown"
            )
            await query.edit_message_text(
                f"✅ VIP file sent for *{game}*.",
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"paid send_document failed for {user_id}: {e}")
            await query.edit_message_text(
                f"❌ VIP file bhejne mein error: `{str(e)[:150]}`",
                parse_mode="Markdown"
            )
        return

    # ---- BACK ----
    if data == "back_main":
        await query.answer()
        await query.edit_message_text("Select a game:", reply_markup=game_menu())
        return


# ---------------- FILE_ID CAPTURE (ADMIN) ----------------
async def capture_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin file bheje + caption /save → bot file_id dega."""
    user_id = update.effective_user.id

    if ADMIN_ID and user_id != ADMIN_ID:
        await update.message.reply_text("❌ Yeh command sirf admin ke liye hai.")
        return

    msg = update.message
    file_obj = None

    if msg.document:
        file_obj = msg.document
    elif msg.video:
        file_obj = msg.video
    elif msg.audio:
        file_obj = msg.audio
    elif msg.photo:
        file_obj = msg.photo[-1]
    elif msg.animation:
        file_obj = msg.animation

    if not file_obj:
        await msg.reply_text(
            "❌ Koi file nahi mili.\n\n"
            "📎 File bhejo caption ke saath `/save`."
        )
        return

    size_mb = getattr(file_obj, "file_size", 0) / 1024 / 1024
    name = getattr(file_obj, "file_name", "N/A")

    await msg.reply_text(
        f"✅ **File ID captured!**\n\n"
        f"📄 **Name:** `{name}`\n"
        f"📊 **Size:** {size_mb:.2f} MB\n\n"
        f"🔑 **File ID:**\n"
        f"`{file_obj.file_id}`\n\n"
        f"👆 Copy karke FREE_FILES ya PAID_FILES mein daalo.",
        parse_mode="Markdown"
    )
    logger.info(f"Admin captured file_id: {file_obj.file_id}")


# ---------------- MAIN ----------------
def main():
    if not BOT_TOKEN:
        raise SystemExit("❌ BOT_TOKEN missing! .env file check karo.")
    if not FORCE_CHANNEL:
        logger.warning("⚠️ FORCE_CHANNEL not set — force-join disabled.")
    if not ADMIN_USERNAME:
        logger.warning("⚠️ ADMIN_USERNAME not set — DM button disabled.")
    if ADMIN_ID == 0:
        logger.warning("⚠️ ADMIN_ID not set — /save sabke liye khula hai!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", get_id))
    app.add_handler(CallbackQueryHandler(button_handler))

    # Admin file_id capture — /save caption ke saath
    app.add_handler(MessageHandler(
        (filters.Document.ALL | filters.VIDEO | filters.AUDIO |
         filters.PHOTO | filters.ANIMATION) &
        filters.CaptionRegex(r"(?i)^/save"),
        capture_file_id
    ))

    logger.info("🤖 Bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
