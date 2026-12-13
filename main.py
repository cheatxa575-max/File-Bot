import os
import logging
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# FadeHost mein yeh variables daalna
FORCE_CHANNEL = os.getenv("FORCE_CHANNEL") # e.g. "@your_channel" ya "-100123456789"
CHANNEL_LINK = os.getenv("CHANNEL_LINK")   # e.g. "https://t.me/your_channel"
FEEDBACK_LINK = os.getenv("FEEDBACK_LINK") # e.g. "https://t.me/your_feedback"

# ⚠️ NAYA: Admin ka Telegram Username (bina @ ke)
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME") # e.g. "YourAdminUsername"

# ⚠️ Yahan apni Files ke Link ya File ID daalo
FILES = {
    "BGMI": "https://example.com/bgmi_file.zip",
    "BGMI_AIR": "https://example.com/bgmi_air_file.zip",
    "PUBG_GLOBAL": "https://example.com/pubg_global_file.zip",
    "BGMI_KR": "https://example.com/bgmi_kr_file.zip"
}

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def is_member(user_id, context):
    try:
        member = await context.bot.get_chat_member(chat_id=FORCE_CHANNEL, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception as e:
        logging.error(f"Error checking member: {e}")
        return False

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

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if await is_member(user_id, context):
        await update.message.reply_text("Welcome! Select a game:", reply_markup=game_menu())
    else:
        await update.message.reply_text(
            "⚠️ Bot use karne ke liye pehle hamara channel follow karein!",
            reply_markup=join_menu()
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    if data == "verify_join":
        await query.answer()
        if await is_member(user_id, context):
            await query.edit_message_text("✅ Verified! Select a game:", reply_markup=game_menu())
        else:
            await query.answer("❌ Aapne abhi tak channel join nahi kiya hai!", show_alert=True)

    elif data.startswith("game:"):
        await query.answer()
        game = data.split(":")[1]
        kb = [
            [InlineKeyboardButton("💎 Paid Server (VIP CORE)", callback_data=f"paid:{game}")],
            [InlineKeyboardButton("🎁 Public Server (FREE CORE)", callback_data=f"free:{game}")],
            [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
        ]
        await query.edit_message_text(f"Selected: {game}\nChoose server type:", reply_markup=InlineKeyboardMarkup(kb))

    elif data.startswith("free:"):
        await query.answer()
        game = data.split(":")[1]
        await query.edit_message_text(f"⏳ Sending file for {game}...")
        
        file_url = FILES.get(game)
        if file_url:
            try:
                # 1. File bhej raha hai
                await context.bot.send_document(chat_id=user_id, document=file_url, caption=f"✅ Here is your file for {game}!")
                
                # 2. Niche Key lene ka button bhej raha hai
                if ADMIN_USERNAME:
                    key_kb = [[InlineKeyboardButton("🔑 Get Key (DM Admin)", url=f"https://t.me/{ADMIN_USERNAME}")]]
                    await context.bot.send_message(
                        chat_id=user_id, 
                        text="🔑 **Key lene ke liye neeche wale button par click karke Admin ko DM karein.**", 
                        reply_markup=InlineKeyboardMarkup(key_kb),
                        parse_mode="Markdown"
                    )
                else:
                    await context.bot.send_message(chat_id=user_id, text="⚠️ Admin username set nahi hai. Admin se contact karein.")
                    
            except Exception as e:
                await context.bot.send_message(chat_id=user_id, text=f"Error sending file. Admin se contact karein.")
        else:
            await context.bot.send_message(chat_id=user_id, text="File not found.")

    elif data.startswith("paid:"):
        await query.answer()
        game = data.split(":")[1]
        
        # Paid server par bhi direct DM ka button de dete hain
        kb = []
        if ADMIN_USERNAME:
            kb.append([InlineKeyboardButton("💬 Buy VIP (DM Admin)", url=f"https://t.me/{ADMIN_USERNAME}")])
            
        await query.edit_message_text(
            f"💎 *Paid Server (VIP CORE) for {game}*\n\nVIP access aur Key ke liye Admin se contact karein.", 
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(kb) if kb else None
        )

    elif data == "back_main":
        await query.answer()
        await query.edit_message_text("Select a game:", reply_markup=game_menu())

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
