import os
import json
import logging
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

load_dotenv()

BOT_TOKEN       = os.getenv("BOT_TOKEN")
ADMIN_ID        = int(os.getenv("ADMIN_ID", "0"))
FORCE_CHANNEL   = os.getenv("FORCE_CHANNEL")
CHANNEL_LINK    = os.getenv("CHANNEL_LINK", "https://t.me/")
FEEDBACK_LINK   = os.getenv("FEEDBACK_LINK", "https://t.me/")
ADMIN_USERNAME  = os.getenv("ADMIN_USERNAME")
QR_CODE_FILE_ID = os.getenv("QR_CODE_FILE_ID", "")   # QR image ka file_id
UPI_ID          = os.getenv("UPI_ID", "")             # UPI ID (text)

# ---------------- FILES ----------------
FREE_FILES = {
    "BGMI": "BQACAgUAAxkBAAMfax5NFfi-aQqzvKVl2rCxYOgF6tcAAmQmAAIxcflUgENteawKikw9BA",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAMsax5R3-7QQtHBIH2N66cSmmldY6cAAnUmAAIxcflUFO4aNhcpihc9BA",
    "BGMI_KR": "BQACAgUAAxkBAAMwax5ShTlAbYz_9VwywyjA-1PcimoAAnsmAAIxcflUKwGDpjDUu1U9BA",
}

PAID_FILES = {
    "BGMI": "BQACAgUAAxkBAAMmax5O6cOVR4AsgLMN5T4M5Es-GjoAAmwmAAIxcflUxYxVm871fRE9BA",
    "BGMI_AIR": "BQACAgUAAxkBAAMoax5PfTHAylbjB0NWnO7MC2zjSIAAAm4mAAIxcflUDyB9Q0BDMjY9BA",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAMqax5RDac-wZAK00-RQB_CIfzef60AAnImAAIxcflUUTGHb1H2Ubo9BA",
    "BGMI_KR": "BQACAgUAAxkBAAMuax5SOUXYn5JcjAYC8OTzdzphH7wAAnomAAIxcflUBS-anTY4IeQ9BA",
}

VIDEOS = {
    "BGMI": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "BGMI_AIR": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "PUBG_GLOBAL": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "BGMI_KR": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
}

# ---------------- PAYMENT PLANS ----------------
# Note: User ne 171/173/177 days likha tha — prices ke hisaab se 1/3/7 days maana hai
PAYMENT_PLANS = {
    "p_12h": {"label": "12 Hours", "amount": 50,   "order": 2},
    "p_1d":  {"label": "1 Day",    "amount": 99,  "order": 3},
    "p_3d":  {"label": "3 Days",   "amount": 199,  "order": 4},
    "p_7d":  {"label": "7 Days",   "amount": 299,  "order": 5},
    "p_14d": {"label": "15 Days",  "amount": 449,  "order": 6},
    "p_30d": {"label": "30 Days",  "amount": 599,  "order": 7},
    "p_60d": {"label": "60 Days",  "amount": 699, "order": 8},
}


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# ---------------- PAYMENT STORAGE ----------------
PAYMENTS_FILE = "payments.json"

def load_payments():
    try:
        if os.path.exists(PAYMENTS_FILE):
            with open(PAYMENTS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load payments: {e}")
    return {}

def save_payments():
    try:
        with open(PAYMENTS_FILE, "w") as f:
            json.dump(payments, f, indent=2)
    except Exception as e:
        logger.error(f"save payments: {e}")

payments = load_payments()      # { payment_id: {...} }
user_context = {}               # { user_id: { game, plan_key } }

def generate_payment_id():
    max_n = 0
    for k in payments.keys():
        if k.startswith("P") and k[1:].isdigit():
            max_n = max(max_n, int(k[1:]))
    return f"P{max_n + 1:04d}"


# ---------------- MEMBERSHIP CHECK ----------------
async def is_member(user_id, context):
    if not FORCE_CHANNEL:
        return True   # force-join disabled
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
        logger.error(f"Member check error: {e}")
        return False    # STRICT — fail closed so user sees join menu


# ---------------- KEYBOARDS ----------------
def game_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("BGMI", callback_data="game:BGMI")],
        [InlineKeyboardButton("BGMI AIR", callback_data="game:BGMI_AIR")],
        [InlineKeyboardButton("PUBG GLOBAL", callback_data="game:PUBG_GLOBAL")],
        [InlineKeyboardButton("BGMI KR", callback_data="game:BGMI_KR")],
    ])

def join_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Follow Channel", url=CHANNEL_LINK)],
        [InlineKeyboardButton("💬 Feedback Channel", url=FEEDBACK_LINK)],
        [InlineKeyboardButton("✅ Verify Join", callback_data="verify_join")],
    ])

def server_menu(game):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎁 Public Server (FREE)", callback_data=f"free:{game}")],
        [InlineKeyboardButton("💎 Paid Server (VIP)", callback_data=f"paid:{game}")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")],
    ])

def plans_menu(game):
    kb = []
    for key, plan in sorted(PAYMENT_PLANS.items(), key=lambda x: x[1]["order"]):
        kb.append([InlineKeyboardButton(
            f"{plan['label']} — ₹{plan['amount']}",
            callback_data=f"plan:{game}:{key}"
        )])
    kb.append([InlineKeyboardButton("🔙 Back to Games", callback_data="back_main")])
    return InlineKeyboardMarkup(kb)

def admin_action_menu(payment_id):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Approve", callback_data=f"approve:{payment_id}"),
        InlineKeyboardButton("❌ Reject",  callback_data=f"reject:{payment_id}"),
    ]])


# ---------------- QR SHOW ----------------
async def show_qr(chat_id, context):
    text = "💳 *Payment Details*\n\n"
    if UPI_ID:
        text += f"UPI ID: `{UPI_ID}`\n\n"
    text += "📸 QR scan karke payment karein\n"
    text += "Phir *screenshot bhejein* yahan 👇"

    if QR_CODE_FILE_ID and not QR_CODE_FILE_ID.startswith("PLACEHOLDER"):
        try:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=QR_CODE_FILE_ID,
                caption=text,
                parse_mode="Markdown"
            )
            return
        except Exception as e:
            logger.error(f"QR send failed: {e}")

    await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")


# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_context.pop(user_id, None)   # clear pending

    if await is_member(user_id, context):
        await update.message.reply_text(
            "👋 Welcome! Select a game:", reply_markup=game_menu()
        )
    else:
        await update.message.reply_text(
            "⚠️ Bot use karne ke liye pehle hamara channel follow karein!",
            reply_markup=join_menu()
        )


# ---------------- BUTTON HANDLER ----------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    # ---- Admin actions ----
    if data.startswith("approve:") or data.startswith("reject:"):
        await handle_admin_action(query, context, user_id, data)
        return

    # ---- Membership gate ----
    if data.startswith(("game:", "free:", "paid:", "plan:")):
        if not await is_member(user_id, context):
            await query.answer(
                "⚠️ Pehle channel join karein! /start bhejein.",
                show_alert=True
            )
            return

    # ---- VERIFY ----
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
        await query.edit_message_text(
            f"🎮 Selected: *{game}*\n\nChoose server type:",
            parse_mode="Markdown",
            reply_markup=server_menu(game)
        )
        return

    # ---- FREE ----
    if data.startswith("free:"):
        await query.answer("⏳ File bhej raha hai...")
        game = data.split(":")[1]
        file_id = FREE_FILES.get(game)

        if not file_id or file_id.startswith("PLACEHOLDER"):
            await query.edit_message_text(
                f"❌ *{game}* ki FREE file abhi available nahi hai.",
                parse_mode="Markdown"
            )
            return

        try:
            # Video pehle (agar set)
            vid = VIDEOS.get(game)
            if vid and not vid.startswith("PLACEHOLDER"):
                try:
                    await context.bot.send_video(
                        chat_id=user_id, video=vid,
                        caption=f"🎬 *{game}* — Tutorial",
                        parse_mode="Markdown"
                    )
                except Exception as e:
                    logger.warning(f"video fail: {e}")

            await context.bot.send_document(
                chat_id=user_id, document=file_id,
                caption=f"🎁 FREE file for *{game}*!",
                parse_mode="Markdown"
            )
            await query.edit_message_text(
                f"✅ Free file sent for *{game}*.",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 Back", callback_data="back_main")
                ]])
            )

            if ADMIN_USERNAME:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔑 *Key lene ke liye Admin ko DM karein:*",
                    parse_mode="Markdown",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🔑 Get Key",
                            url=f"https://t.me/{ADMIN_USERNAME}")
                    ]])
                )
        except Exception as e:
            logger.error(f"free send failed: {e}")
            await query.edit_message_text(f"❌ Error: `{str(e)[:150]}`", parse_mode="Markdown")
        return

    # ---- PAID → Show Plans ----
    if data.startswith("paid:"):
        await query.answer()
        game = data.split(":")[1]

        file_id = PAID_FILES.get(game)
        if not file_id or file_id.startswith("PLACEHOLDER"):
            await query.edit_message_text(
                f"💎 *{game}* VIP abhi available nahi hai.\nAdmin se contact karein.",
                parse_mode="Markdown"
            )
            return

        await query.edit_message_text(
            f"💎 *Paid Server for {game}*\n\n"
            f"📅 Apna plan select karein:",
            parse_mode="Markdown",
            reply_markup=plans_menu(game)
        )
        return

    # ---- PLAN SELECTED → Show QR ----
    if data.startswith("plan:"):
        parts = data.split(":")
        game = parts[1]
        plan_key = parts[2]
        plan = PAYMENT_PLANS.get(plan_key)
        if not plan:
            await query.answer("Invalid plan", show_alert=True)
            return

        user_context[user_id] = {"game": game, "plan_key": plan_key}

        await query.answer()
        await query.edit_message_text(
            f"💳 *{plan['label']}* — ₹{plan['amount']}\n"
            f"🎮 Game: {game}\n\n"
            f"👇 Payment karein, phir screenshot bhejein:",
            parse_mode="Markdown"
        )
        await show_qr(user_id, context)
        return

    # ---- BACK ----
    if data == "back_main":
        await query.answer()
        await query.edit_message_text(
            "Select a game:", reply_markup=game_menu()
        )
        return


# ---------------- ADMIN APPROVE / REJECT ----------------
async def handle_admin_action(query, context, user_id, data):
    if ADMIN_ID and user_id != ADMIN_ID:
        await query.answer("❌ Only admin", show_alert=True)
        return

    action, payment_id = data.split(":", 1)
    payment = payments.get(payment_id)
    if not payment:
        await query.answer("❌ Payment not found", show_alert=True)
        return
    if payment["status"] != "pending":
        await query.answer(f"Already {payment['status']}", show_alert=True)
        return

    buyer_id = payment["user_id"]
    game     = payment["game"]
    plan     = PAYMENT_PLANS[payment["plan_key"]]

    if action == "approve":
        payment["status"] = "approved"
        save_payments()

        await query.answer("✅ Approved!")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(
            f"✅ Payment `{payment_id}` approved\n"
            f"📤 Delivering to user...",
            parse_mode="Markdown"
        )

        # ---- Deliver file + video ----
        delivered = []
        file_id = PAID_FILES.get(game)
        if file_id and not file_id.startswith("PLACEHOLDER"):
            try:
                await context.bot.send_document(
                    chat_id=buyer_id, document=file_id,
                    caption=f"💎 VIP file — *{game}* ({plan['label']})",
                    parse_mode="Markdown"
                )
                delivered.append("file")
            except Exception as e:
                logger.error(f"file delivery: {e}")

        vid = VIDEOS.get(game)
        if vid and not vid.startswith("PLACEHOLDER"):
            try:
                await context.bot.send_video(
                    chat_id=buyer_id, video=vid,
                    caption=f"🎬 {game} steps video",
                    parse_mode="Markdown"
                )
                delivered.append("video")
            except Exception as e:
                logger.error(f"video delivery: {e}")

        # ---- Confirm to buyer ----
        try:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=f"✅ *Payment Approved!*\n\n"
                     f"🆔 `{payment_id}`\n"
                     f"🎮 {game} — {plan['label']}\n"
                     f"💰 ₹{plan['amount']}\n\n"
                     f"🔑 Key Admin jaldi bhejega.",
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"confirm to buyer: {e}")

        await query.message.reply_text(
            f"✅ Delivered: {', '.join(delivered) if delivered else 'nothing'}\n"
            f"🔑 Ab key bhejo:\n"
            f"`/key {payment_id} <KEY_VALUE>`",
            parse_mode="Markdown"
        )

    else:  # reject
        payment["status"] = "rejected"
        save_payments()

        await query.answer("❌ Rejected")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(f"❌ Payment `{payment_id}` rejected", parse_mode="Markdown")

        try:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=f"❌ *Payment Rejected*\n\n"
                     f"🆔 `{payment_id}`\n"
                     f"Screenshot verify nahi hui. Admin se contact karein.",
                parse_mode="Markdown"
            )
        except Exception as e:
            logger.error(f"reject notify: {e}")


# ---------------- SCREENSHOT HANDLER ----------------
async def handle_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = update.effective_user

    if user_id not in user_context:
        return    # no active payment context → ignore

    ctx = user_context.pop(user_id)
    game     = ctx["game"]
    plan_key = ctx["plan_key"]
    plan     = PAYMENT_PLANS.get(plan_key)
    if not plan:
        return

    # Create payment record
    payment_id = generate_payment_id()
    payments[payment_id] = {
        "user_id": user_id,
        "username": user.username or user.first_name or str(user_id),
        "game": game,
        "plan_key": plan_key,
        "plan_label": plan["label"],
        "amount": plan["amount"],
        "status": "pending",
        "key": None,
        "key_sent": False,
        "created_at": datetime.now().isoformat(),
    }
    save_payments()

    # Forward screenshot to admin
    if ADMIN_ID:
        try:
            await context.bot.forward_message(
                chat_id=ADMIN_ID,
                from_chat_id=user_id,
                message_id=update.message.message_id
            )
        except Exception as e:
            logger.error(f"forward screenshot: {e}")

        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"💳 *New Payment Request*\n\n"
                    f"🆔 ID: `{payment_id}`\n"
                    f"👤 @{user.username or 'N/A'} (`{user_id}`)\n"
                    f"🎮 Game: {game}\n"
                    f"📅 Plan: {plan['label']}\n"
                    f"💰 ₹{plan['amount']}\n\n"
                    f"⬆️ Screenshot verify karo:"
                ),
                parse_mode="Markdown",
                reply_markup=admin_action_menu(payment_id)
            )
        except Exception as e:
            logger.error(f"admin notify: {e}")

    # Confirm to user
    await update.message.reply_text(
        f"✅ *Screenshot received!*\n\n"
        f"🆔 Payment ID: `{payment_id}`\n"
        f"🎮 {game} — {plan['label']}\n"
        f"💰 ₹{plan['amount']}\n\n"
        f"⏳ Admin verify karega. Approve hone pe file + video + key milega.",
        parse_mode="Markdown"
    )


# ---------------- ADMIN COMMANDS ----------------
async def cmd_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        await update.message.reply_text("❌ Admin only")
        return

    parts = update.message.text.split(None, 2)
    if len(parts) < 3:
        await update.message.reply_text(
            "Usage: `/key <payment_id> <key_value>`\n"
            "Example: `/key P0001 ABCD-1234`",
            parse_mode="Markdown"
        )
        return

    payment_id = parts[1].strip()
    key_value  = parts[2].strip()

    payment = payments.get(payment_id)
    if not payment:
        await update.message.reply_text(f"❌ Payment `{payment_id}` nahi mila", parse_mode="Markdown")
        return
    if payment["status"] != "approved":
        await update.message.reply_text(
            f"❌ Status: {payment['status']}. Pehle approve karein"
        )
        return
    if payment.get("key_sent"):
        await update.message.reply_text("⚠️ Key already sent")
        return

    try:
        await context.bot.send_message(
            chat_id=payment["user_id"],
            text=(
                f"🔑 *Your Key*\n\n"
                f"🆔 Payment: `{payment_id}`\n"
                f"🎮 Game: {payment['game']}\n"
                f"📅 Plan: {payment['plan_label']}\n\n"
                f"🔐 *Key:*\n`{key_value}`\n\n"
                f"✅ Enjoy!"
            ),
            parse_mode="Markdown"
        )
        payment["key"] = key_value
        payment["key_sent"] = True
        save_payments()
        await update.message.reply_text(f"✅ Key sent for `{payment_id}`", parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Failed: {e}")


async def cmd_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    pending = [(pid, p) for pid, p in payments.items() if p["status"] == "pending"]
    if not pending:
        await update.message.reply_text("✅ No pending payments")
        return

    text = "⏳ *Pending Payments:*\n\n"
    for pid, p in pending:
        text += (
            f"`{pid}` — @{p['username']}\n"
            f"  {p['game']} / {p['plan_label']} / ₹{p['amount']}\n\n"
        )
    await update.message.reply_text(text, parse_mode="Markdown")


# ---------------- /save (File ID Capture) ----------------
async def capture_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    msg = update.message
    obj = None
    kind = None
    if msg.document: obj, kind = msg.document, "DOCUMENT"
    elif msg.video:  obj, kind = msg.video, "VIDEO"
    elif msg.photo:  obj, kind = msg.photo[-1], "PHOTO"
    elif msg.animation: obj, kind = msg.animation, "ANIMATION"

    if not obj:
        return

    size = getattr(obj, "file_size", 0) / 1024 / 1024
    name = getattr(obj, "file_name", "N/A")

    await msg.reply_text(
        f"✅ *{kind} ID*\n\n"
        f"📄 `{name}`\n"
        f"📊 {size:.2f} MB\n\n"
        f"🔑 `{obj.file_id}`\n\n"
        f"👆 Copy karo",
        parse_mode="Markdown"
    )


# ---------------- MAIN ----------------
def main():
    if not BOT_TOKEN:
        raise SystemExit("❌ BOT_TOKEN missing!")
    if not ADMIN_ID:
        logger.warning("⚠️ ADMIN_ID missing — payment approval nahi hoga!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("key", cmd_key))
    app.add_handler(CommandHandler("pending", cmd_pending))
    app.add_handler(CallbackQueryHandler(button_handler))

    # /save caption wali files → file_id capture
    app.add_handler(MessageHandler(
        (filters.Document.ALL | filters.VIDEO | filters.PHOTO) &
        filters.CaptionRegex(r"(?i)^/save"),
        capture_file_id
    ))

    # Screenshot handler (photo ya image document) — payment ke liye
    app.add_handler(MessageHandler(
        filters.PHOTO | filters.Document.IMAGE,
        handle_screenshot
    ))

    logger.info("🤖 Bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
