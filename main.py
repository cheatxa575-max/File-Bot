import os
import json
import logging
import secrets
import string
import asyncio
from datetime import datetime, timedelta
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

load_dotenv()

# ---------------- CONFIG ----------------
BOT_TOKEN       = os.getenv("BOT_TOKEN")
ADMIN_ID        = int(os.getenv("ADMIN_ID", "0"))
FORCE_CHANNEL   = os.getenv("FORCE_CHANNEL")
CHANNEL_LINK    = os.getenv("CHANNEL_LINK", "https://t.me/")
FEEDBACK_LINK   = os.getenv("FEEDBACK_LINK", "https://t.me/")
ADMIN_USERNAME  = os.getenv("ADMIN_USERNAME")
QR_CODE_FILE_ID = os.getenv("QR_CODE_FILE_ID", "")
UPI_ID          = os.getenv("UPI_ID", "")

SHADOW_CHAT_CHANNEL = os.getenv("SHADOW_CHAT_CHANNEL")
SHADOW_CHAT_LINK    = os.getenv("SHADOW_CHAT_LINK", "https://t.me/")
FEEDBACK_CHANNEL    = os.getenv("FEEDBACK_CHANNEL")

WELCOME_PHOTO_FILE_ID = os.getenv("WELCOME_PHOTO_FILE_ID", "")
ALERT_VOICE_FILE_ID   = os.getenv("ALERT_VOICE_FILE_ID", "")


# ---------------- FILES ----------------
FREE_FILES = {
    "BGMI":        "BQACAgUAAxkBAAPTayAdIsU1-wswDDXeUfR17orjoTwAAlUkAAKG0QABVcLwYllqaJ2GPQQ",
    "BGMI_AIR":    "BQACAgUAAxkBAAPhayAgdVdqoNslpl4oRoBVkHAMh-EAAlkkAAKG0QABVfGYHNw055zUPQQ",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAPVayAeAAF_iXqTWqz532KonEO5aHPzAAJWJAAChtEAAVUM0xx9OhY5xz0E",
    "BGMI_KR":     "BQACAgUAAxkBAAPfayAe_tiDgTpa__BgLc_9YCeF4SIAAlgkAAKG0QABVQ7-6y4KjwO_PQQ",
}

PAID_FILES = {
    "BGMI":        "BQACAgUAAxkBAAPRayAceoZiGxedbITEPDilVkqhXBYAAlQkAAKG0QABVbDKskKIMHiyPQQ",
    "BGMI_AIR":    "BQACAgUAAxkBAAPIax_5amBQ1XfoDAQSiXUdwrsyjnMAAiokAAKG0QABVaZalf7mSRi6PQQ",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAPXayAeRBbyYnhJLnivnLe30u5FDPkAAlckAAKG0QABVfmk2r1TE1brPQQ",
    "BGMI_KR":     "BQACAgUAAxkBAAPfayAe_tiDgTpa__BgLc_9YCeF4SIAAlgkAAKG0QABVQ7-6y4KjwO_PQQ",
}

VIDEOS = {
    "BGMI":        "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "BGMI_AIR":    "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "PUBG_GLOBAL": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "BGMI_KR":     "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
}

GAME_TITLES = {
    "BGMI":        "BGMI OFFICIAL PUBLIC PAK V7",
    "BGMI_AIR":    "BGMI AIR OFFICIAL PUBLIC PAK V7",
    "PUBG_GLOBAL": "PUBG GLOBAL OFFICIAL PUBLIC PAK V7",
    "BGMI_KR":     "BGMI KR OFFICIAL PUBLIC PAK V7",
}

PAK_DESCRIPTION = (
    "━━━━━━━━━━━━━━━━━━\n\n"
    "👑 <b>ESP System</b> 🔽\n"
    "⭐ Item / Vehicle ESP\n"
    "⭐ Enemy Name + Health Bar\n"
    "⭐ ESP Line / Box / Antenna\n"
    "⭐ Map Tracking\n"
    "⭐ Wall Hack\n\n"
    "🤜 <b>Combat Mods</b> 🔽\n"
    "✅ Soft Aimbot\n"
    "✅ Less Recoil Adaptive\n"
    "✅ Small Crosshair\n"
    "✅ Fast Bullet Registration\n\n"
    "🎮 <b>Visual Mods</b> 🔽\n"
    "✔️ Fully Customizable Wall Vision\n"
    "✔️ iPad View\n"
    "✔️ All Skins Menu\n\n"
    "🌿 <b>Environment Control</b> 🔽\n"
    "✅ No Grass\n"
    "✅ No Fog\n\n"
    "⚡️ <b>Ultra Performance</b> 🔽\n"
    "✅ 165 FPS Unlocked\n"
    "✅ No Lag\n"
    "✅ No Crash\n\n"
    "🛡 <b>Advanced Security</b> 🔽\n"
    "✅ Safety Bypass Improved\n"
    "✅ HWID Randomizer\n"
    "✅ No Client Data Error\n"
    "✅ No Security Violation\n\n"
    "🚀 <b>Direct Apply</b> – No Firewall Needed\n\n"
    "⚙️🗂 <i>Everything Fully Customizable</i>\n\n"
    "⚙️ <b>Build By SecureX Rebrand Automation Bot</b> 📬\n\n"
    "➡️ <i>Built for Smooth &amp; Safe Gameplay!</i>"
)


def get_pak_caption(game, prefix=""):
    title = GAME_TITLES.get(game, f"{game} OFFICIAL PUBLIC PAK V7")
    return f"{prefix}<b>{title}</b>\n{PAK_DESCRIPTION}"


# ---------------- PAYMENT PLANS ----------------
PAYMENT_PLANS = {
    "p_12h": {"label": "12 Hours", "amount": 50,   "order": 2},
    "p_1d":  {"label": "1 Day",    "amount": 99,   "order": 3},
    "p_3d":  {"label": "3 Days",   "amount": 199,  "order": 4},
    "p_7d":  {"label": "7 Days",   "amount": 299,  "order": 5},
    "p_14d": {"label": "15 Days",  "amount": 449,  "order": 6},
    "p_30d": {"label": "30 Days",  "amount": 599,  "order": 7},
    "p_60d": {"label": "60 Days",  "amount": 699,  "order": 8},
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

payments = load_payments()
user_context = {}


# ---------------- USER STORAGE (Broadcast) ----------------
USERS_FILE = "users.json"

def load_users():
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r") as f:
                return set(json.load(f))
    except Exception as e:
        logger.error(f"load users: {e}")
    return set()

def save_users():
    try:
        with open(USERS_FILE, "w") as f:
            json.dump(list(all_users), f)
    except Exception as e:
        logger.error(f"save users: {e}")

all_users = load_users()


# ---------------- ALERT VOICE STORAGE ----------------
ALERT_VOICE_FILE = "alert_voice.json"

def load_alert_voice():
    try:
        if os.path.exists(ALERT_VOICE_FILE):
            with open(ALERT_VOICE_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load alert voice: {e}")
    return {}

def save_alert_voice():
    try:
        with open(ALERT_VOICE_FILE, "w") as f:
            json.dump(alert_voice, f)
    except Exception as e:
        logger.error(f"save alert voice: {e}")

alert_voice = load_alert_voice()

# Voice chance (0-100) — default 50%
if "chance" not in alert_voice:
    alert_voice["chance"] = 50
    save_alert_voice()

def should_send_voice():
    """Random decide — voice bhejna hai ya nahi."""
    chance = alert_voice.get("chance", 50)
    if chance <= 0:
        return False
    if chance >= 100:
        return True
    return secrets.randbelow(100) < chance

def get_alert_voice_id():
    """Current voice file_id — runtime override, ya .env fallback"""
    runtime = alert_voice.get("file_id")
    if runtime and not runtime.startswith("PLACEHOLDER"):
        return runtime
    if ALERT_VOICE_FILE_ID and not ALERT_VOICE_FILE_ID.startswith("PLACEHOLDER"):
        return ALERT_VOICE_FILE_ID
    return None


# ---------------- SUBSCRIPTION STORAGE ----------------
SUBSCRIPTIONS_FILE = "subscriptions.json"

PLAN_DURATIONS = {
    "p_12h": 12 * 3600,
    "p_1d":  24 * 3600,
    "p_3d":  3 * 24 * 3600,
    "p_7d":  7 * 24 * 3600,
    "p_14d": 15 * 24 * 3600,
    "p_30d": 30 * 24 * 3600,
    "p_60d": 60 * 24 * 3600,
}

def load_subscriptions():
    try:
        if os.path.exists(SUBSCRIPTIONS_FILE):
            with open(SUBSCRIPTIONS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load subscriptions: {e}")
    return {}

def save_subscriptions():
    try:
        with open(SUBSCRIPTIONS_FILE, "w") as f:
            json.dump(subscriptions, f, indent=2)
    except Exception as e:
        logger.error(f"save subscriptions: {e}")

subscriptions = load_subscriptions()


def get_active_subscription(user_id):
    sub = subscriptions.get(str(user_id))
    if not sub:
        return None
    try:
        expires = datetime.fromisoformat(sub["expires_at"])
        if expires < datetime.now():
            del subscriptions[str(user_id)]
            save_subscriptions()
            return None
        return sub
    except Exception as e:
        logger.error(f"subscription check error: {e}")
        return None


def create_subscription(user_id, plan_key, plan_label, key_value=None):
    duration = PLAN_DURATIONS.get(plan_key, 0)
    if duration <= 0:
        logger.warning(f"Unknown plan: {plan_key}")
        return None

    now = datetime.now()
    existing = subscriptions.get(str(user_id))

    if existing:
        try:
            old_expires = datetime.fromisoformat(existing["expires_at"])
            if old_expires > now:
                now = old_expires
        except Exception:
            pass

    expires = now + timedelta(seconds=duration)

    subscriptions[str(user_id)] = {
        "plan_key": plan_key,
        "plan_label": plan_label,
        "key": key_value or (existing.get("key") if existing else None),
        "started_at": datetime.now().isoformat(),
        "expires_at": expires.isoformat(),
        "duration_seconds": duration,
    }
    save_subscriptions()
    logger.info(f"Subscription created: {user_id} → {plan_label} (expires {expires})")
    return subscriptions[str(user_id)]


def format_time_remaining(expires_at_str):
    try:
        expires = datetime.fromisoformat(expires_at_str)
        delta = expires - datetime.now()
        if delta.total_seconds() <= 0:
            return "Expired"
        days = delta.days
        hours, rem = divmod(delta.seconds, 3600)
        minutes = rem // 60
        if days > 0:
            return f"{days}d {hours}h"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    except Exception:
        return "Unknown"


def generate_payment_id():
    max_n = 0
    for k in payments.keys():
        if k.startswith("P") and k[1:].isdigit():
            max_n = max(max_n, int(k[1:]))
    return f"P{max_n + 1:04d}"


def generate_key(game, plan_key):
    plan_short = {
        "p_12h": "12H", "p_1d": "1D", "p_3d": "3D", "p_7d": "7D",
        "p_14d": "15D", "p_30d": "30D", "p_60d": "60D",
    }.get(plan_key, "XX")
    game_short = {
        "BGMI": "BGMI", "BGMI_AIR": "AIRA",
        "PUBG_GLOBAL": "PUBG", "BGMI_KR": "KR",
    }.get(game, "GAME")

    alphabet = string.ascii_uppercase + string.digits
    for _ in range(10):
        part1 = ''.join(secrets.choice(alphabet) for _ in range(4))
        part2 = ''.join(secrets.choice(alphabet) for _ in range(4))
        new_key = f"{game_short}-{plan_short}-{part1}-{part2}"
        if not any(p.get("key") == new_key for p in payments.values()):
            return new_key
    return f"{game_short}-{plan_short}-XXXX-XXXX"


# ---------------- MEMBERSHIP CHECK ----------------
async def is_member(user_id, context):
    channels = [
        ("main",     FORCE_CHANNEL),
        ("shadow",   SHADOW_CHAT_CHANNEL),
        ("feedback", FEEDBACK_CHANNEL),
    ]

    if not any(chat for _, chat in channels):
        return True

    for label, chat in channels:
        if not chat:
            continue
        try:
            member = await context.bot.get_chat_member(
                chat_id=chat, user_id=user_id
            )
            ok = member.status in ('creator', 'administrator', 'member')
            if not ok and member.status == 'restricted' and getattr(member, 'is_member', False):
                ok = True
            if not ok:
                logger.info(f"User {user_id} not in {label}")
                return False
        except Exception as e:
            logger.error(f"{label} check error: {e}")
            return False
    return True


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
        [InlineKeyboardButton("📢 Main Channel", url=CHANNEL_LINK)],
        [InlineKeyboardButton("💬 Shadow Free Chat", url=SHADOW_CHAT_LINK)],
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


# ---------------- SAFE EDIT HELPER ----------------
async def safe_edit_or_send(query, text, reply_markup=None, parse_mode="HTML"):
    try:
        await query.edit_message_text(
            text,
            parse_mode=parse_mode,
            reply_markup=reply_markup,
        )
    except Exception as e:
        err = str(e).lower()
        if "no text" in err or "message can't be edited" in err or "message to edit" in err:
            try:
                await query.message.delete()
            except Exception:
                pass
            await query.message.chat.send_message(
                text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
            )
        else:
            raise


# ---------------- WELCOME HELPER ----------------
async def send_welcome(target, first_name, member_flag, context):
    if member_flag:
        text = (
            f"<b>🎉 Welcome, {first_name}!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🔥 <b>VIP CORE</b> mein aapka swagat hai!\n\n"
            f"✨ <i>Yahan milega:</i>\n"
            f"  💎 Premium Files (Paid + Free)\n"
            f"  🎬 Step-by-Step Videos\n"
            f"  🔑 Auto Key Delivery\n"
            f"  ⚡ Instant Support\n\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👇 <b>Apna game select karein:</b>"
        )
        kb = game_menu()
    else:
        text = (
            f"<b>⚠️ RUKO, {first_name}!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🔒 Bot use karne ke liye pehle\n"
            f"<b>TEENO channels join</b> karo:\n\n"
            f"  1️⃣ 📢 <b>Main Channel</b>\n"
            f"  2️⃣ 💬 <b>Shadow Free Chat</b>\n"
            f"  3️⃣ 💬 <b>Feedback Channel</b>\n\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"✅ Sab join karke <b>Verify</b> dabao 👇"
        )
        kb = join_menu()

    if WELCOME_PHOTO_FILE_ID and not WELCOME_PHOTO_FILE_ID.startswith("PLACEHOLDER"):
        try:
            await target.reply_photo(
                photo=WELCOME_PHOTO_FILE_ID,
                caption=text,
                parse_mode="HTML",
                reply_markup=kb,
            )
            return
        except Exception as e:
            logger.error(f"welcome photo failed: {e}")

    await target.reply_text(text, parse_mode="HTML", reply_markup=kb)


# ---------------- QR SHOW ----------------
async def show_qr(chat_id, context):
    text = "💳 <b>Payment Details</b>\n\n"
    if UPI_ID:
        text += f"UPI ID: <code>{UPI_ID}</code>\n\n"
    text += "📸 QR scan karke payment karein\n"
    text += "Phir <b>screenshot bhejein</b> yahan 👇"

    if QR_CODE_FILE_ID and not QR_CODE_FILE_ID.startswith("PLACEHOLDER"):
        try:
            await context.bot.send_photo(
                chat_id=chat_id,
                photo=QR_CODE_FILE_ID,
                caption=text,
                parse_mode="HTML",
            )
            return
        except Exception as e:
            logger.error(f"QR send failed: {e}")

    await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")


# ---------------- ERROR HANDLER ----------------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Exception while handling update: {context.error}", exc_info=context.error)


# ---------------- /start ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in all_users:
        all_users.add(user_id)
        save_users()
        logger.info(f"New user registered: {user_id} (total: {len(all_users)})")

    user_context.pop(user_id, None)
    first_name = update.effective_user.first_name or "Dost"
    member = await is_member(user_id, context)
    await send_welcome(update.message, first_name, member, context)


# ---------------- BUTTON HANDLER ----------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    if data.startswith(("approve:", "reject:")):
        await handle_admin_action(query, context, user_id, data)
        return

    if data.startswith(("game:", "free:", "paid:", "plan:")):
        if not await is_member(user_id, context):
            await query.answer(
                "⚠️ Pehle saare channels join karein! /start bhejein.",
                show_alert=True,
            )
            return

    if data == "verify_join":
        if await is_member(user_id, context):
            await query.answer("✅ Verified!")
            first_name = query.from_user.first_name or "Dost"
            try:
                await query.message.delete()
            except Exception:
                pass
            await send_welcome(query.message, first_name, True, context)
        else:
            await query.answer(
                "❌ Aapne saare channels join nahi kiye!\n\n"
                "1. Main Channel\n"
                "2. Shadow Free Chat\n"
                "3. Feedback Channel\n\n"
                "Sab join karo, phir Verify dabao.",
                show_alert=True,
            )
        return

    if data.startswith("game:"):
        await query.answer()
        game = data.split(":")[1]
        await safe_edit_or_send(
            query,
            f"🎮 Selected: <b>{game}</b>\n\nChoose server type:",
            reply_markup=server_menu(game),
        )
        return

    if data.startswith("free:"):
        await query.answer("⏳ File bhej raha hai...")
        game = data.split(":")[1]
        file_id = FREE_FILES.get(game)

        if not file_id or file_id.startswith("PLACEHOLDER"):
            await safe_edit_or_send(
                query,
                f"❌ <b>{game}</b> ki FREE file abhi available nahi hai.",
            )
            return

        try:
            vid = VIDEOS.get(game)
            if vid and not vid.startswith("PLACEHOLDER"):
                try:
                    await context.bot.send_video(
                        chat_id=user_id, video=vid,
                        caption=f"🎬 <b>{game}</b> — Tutorial",
                        parse_mode="HTML",
                    )
                except Exception as e:
                    logger.warning(f"video fail: {e}")

            await context.bot.send_document(
                chat_id=user_id, document=file_id,
                caption=get_pak_caption(game),
                parse_mode="HTML",
            )

            await safe_edit_or_send(
                query,
                f"✅ Free file sent for <b>{game}</b>.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 Back", callback_data="back_main")
                ]]),
            )

            if ADMIN_USERNAME:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔑 <b>Key lene ke liye Admin ko DM karein:</b>",
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton(
                            "🔑 Get Key",
                            url=f"https://t.me/{ADMIN_USERNAME}",
                        )
                    ]]),
                )
        except Exception as e:
            logger.error(f"free send failed: {e}")
            await safe_edit_or_send(
                query,
                f"❌ Error: <code>{str(e)[:150]}</code>",
            )
        return

    if data.startswith("paid:"):
        await query.answer()
        game = data.split(":")[1]

        if not PAID_FILES.get(game) or PAID_FILES.get(game).startswith("PLACEHOLDER"):
            await safe_edit_or_send(
                query,
                f"💎 <b>{game}</b> VIP abhi available nahi hai.\nAdmin se contact karein.",
            )
            return

        sub = get_active_subscription(user_id)
        if sub:
            time_left = format_time_remaining(sub["expires_at"])
            await query.answer(f"✅ Access valid! {time_left} remaining", show_alert=False)

            try:
                vid = VIDEOS.get(game)
                if vid and not vid.startswith("PLACEHOLDER"):
                    try:
                        await context.bot.send_video(
                            chat_id=user_id, video=vid,
                            caption=f"🎬 <b>{game}</b> — Steps Video",
                            parse_mode="HTML",
                        )
                    except Exception as e:
                        logger.warning(f"sub video fail: {e}")

                vip_prefix = (
                    f"<b>💎 VIP ACCESS — {sub['plan_label']}</b>\n"
                    f"⏳ Valid for: <b>{time_left}</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n\n"
                )
                await context.bot.send_document(
                    chat_id=user_id,
                    document=PAID_FILES[game],
                    caption=get_pak_caption(game, prefix=vip_prefix),
                    parse_mode="HTML",
                )

                sub_key = sub.get("key")
                if sub_key:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=(
                            f"🔑 <b>Your Key:</b> <code>{sub_key}</code>\n"
                            f"⏳ Valid for: <b>{time_left}</b>"
                        ),
                        parse_mode="HTML",
                    )

                await safe_edit_or_send(
                    query,
                    f"✅ <b>VIP File Sent</b>\n\n"
                    f"🎮 <b>{game}</b>\n"
                    f"📅 {sub['plan_label']}\n"
                    f"⏳ Remaining: <b>{time_left}</b>",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🔙 Back", callback_data="back_main")
                    ]]),
                )
            except Exception as e:
                logger.error(f"sub delivery error: {e}")
                await safe_edit_or_send(
                    query,
                    f"❌ Error: <code>{str(e)[:150]}</code>",
                )
            return

        await safe_edit_or_send(
            query,
            f"💎 <b>Paid Server for {game}</b>\n\n"
            f"📅 Apna plan select karein:",
            reply_markup=plans_menu(game),
        )
        return

    if data.startswith("plan:"):
        _, game, plan_key = data.split(":")
        plan = PAYMENT_PLANS.get(plan_key)
        if not plan:
            await query.answer("Invalid plan", show_alert=True)
            return

        user_context[user_id] = {"game": game, "plan_key": plan_key}

        await query.answer()
        await safe_edit_or_send(
            query,
            f"💳 <b>{plan['label']}</b> — ₹{plan['amount']}\n"
            f"🎮 Game: <b>{game}</b>\n\n"
            f"👇 Payment karein, phir screenshot bhejein:",
        )
        await show_qr(user_id, context)
        return

    if data == "back_main":
        await query.answer()
        await safe_edit_or_send(
            query,
            "Select a game:",
            reply_markup=game_menu(),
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
        auto_key = generate_key(game, payment["plan_key"])
        payment["key"] = auto_key
        payment["key_sent"] = True
        save_payments()

        create_subscription(buyer_id, payment["plan_key"], plan["label"], key_value=auto_key)

        await query.answer("✅ Approved!")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass

        time_left = format_time_remaining(subscriptions[str(buyer_id)]["expires_at"])

        await query.message.reply_text(
            f"✅ Payment <code>{payment_id}</code> approved\n"
            f"🔑 Key: <code>{auto_key}</code>\n"
            f"⏳ Subscription: <b>{plan['label']}</b> ({time_left})\n"
            f"📤 Delivering...",
            parse_mode="HTML",
        )

        delivered = []

        vid = VIDEOS.get(game)
        if vid and not vid.startswith("PLACEHOLDER"):
            try:
                await context.bot.send_video(
                    chat_id=buyer_id, video=vid,
                    caption=f"🎬 <b>{game}</b> — Steps Video",
                    parse_mode="HTML",
                )
                delivered.append("video")
            except Exception as e:
                logger.error(f"video delivery: {e}")

        file_id = PAID_FILES.get(game)
        if file_id and not file_id.startswith("PLACEHOLDER"):
            try:
                vip_prefix = (
                    f"<b>💎 VIP CORE — {plan['label']}</b>\n"
                    f"🆔 <code>{payment_id}</code>\n"
                    f"⏳ Valid for: <b>{time_left}</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n\n"
                )
                await context.bot.send_document(
                    chat_id=buyer_id,
                    document=file_id,
                    caption=get_pak_caption(game, prefix=vip_prefix),
                    parse_mode="HTML",
                )
                delivered.append("file")
            except Exception as e:
                logger.error(f"file delivery: {e}")

        try:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=(
                    f"🎉 <b>Payment Approved!</b>\n"
                    f"━━━━━━━━━━━━━━━━━━\n\n"
                    f"🆔 <code>{payment_id}</code>\n"
                    f"🎮 {game}\n"
                    f"📅 {plan['label']}\n"
                    f"💰 ₹{plan['amount']}\n"
                    f"⏳ Valid for: <b>{time_left}</b>\n\n"
                    f"🔐 <b>Your Key:</b>\n"
                    f"<code>{auto_key}</code>\n\n"
                    f"✨ Ab aap <b>sabhi games</b> ke paid files access kar sakte hain!\n"
                    f"📌 Key save kar lo!",
                ),
                parse_mode="HTML",
            )
            delivered.append("key")
        except Exception as e:
            logger.error(f"key delivery: {e}")

        await query.message.reply_text(
            f"✅ Delivered: {', '.join(delivered) if delivered else '❌ nothing'}",
        )

    else:
        payment["status"] = "rejected"
        save_payments()

        await query.answer("❌ Rejected")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(
            f"❌ Payment <code>{payment_id}</code> rejected",
            parse_mode="HTML",
        )

        try:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=(
                    f"❌ <b>Payment Rejected</b>\n\n"
                    f"🆔 <code>{payment_id}</code>\n"
                    f"Screenshot verify nahi hui. Admin se contact karein."
                ),
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"reject notify: {e}")


# ---------------- SCREENSHOT HANDLER ----------------
async def handle_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = update.effective_user

    if user_id not in user_context:
        return

    ctx = user_context.pop(user_id)
    game     = ctx["game"]
    plan_key = ctx["plan_key"]
    plan     = PAYMENT_PLANS.get(plan_key)
    if not plan:
        return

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

    if ADMIN_ID:
        try:
            await context.bot.forward_message(
                chat_id=ADMIN_ID,
                from_chat_id=user_id,
                message_id=update.message.message_id,
            )
        except Exception as e:
            logger.error(f"forward screenshot: {e}")

        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"💳 <b>New Payment Request</b>\n\n"
                    f"🆔 <code>{payment_id}</code>\n"
                    f"👤 @{user.username or 'N/A'} (<code>{user_id}</code>)\n"
                    f"🎮 {game}\n"
                    f"📅 {plan['label']}\n"
                    f"💰 ₹{plan['amount']}\n\n"
                    f"⬆️ Screenshot verify karo:"
                ),
                parse_mode="HTML",
                reply_markup=admin_action_menu(payment_id),
            )
        except Exception as e:
            logger.error(f"admin notify: {e}")

    await update.message.reply_text(
        f"✅ <b>Screenshot received!</b>\n\n"
        f"🆔 Payment ID: <code>{payment_id}</code>\n"
        f"🎮 {game} — {plan['label']}\n"
        f"💰 ₹{plan['amount']}\n\n"
        f"⏳ Admin verify karega. Approve hone pe file + video + key milega.\n"
        f"✨ Ek baar payment = <b>sabhi games</b> access!",
        parse_mode="HTML",
    )


# ---------------- ADMIN COMMANDS ----------------
async def cmd_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    parts = update.message.text.split(None, 2)
    if len(parts) < 3:
        await update.message.reply_text(
            "Usage: <code>/key P0001 ABCD-1234</code>", parse_mode="HTML"
        )
        return

    payment_id = parts[1].strip()
    key_value  = parts[2].strip()

    payment = payments.get(payment_id)
    if not payment:
        await update.message.reply_text(f"❌ {payment_id} not found")
        return
    if payment["status"] != "approved":
        await update.message.reply_text(f"❌ Status: {payment['status']}")
        return
    if payment.get("key_sent"):
        await update.message.reply_text("⚠️ Key already sent (auto)")
        return

    try:
        await context.bot.send_message(
            chat_id=payment["user_id"],
            text=(
                f"🔑 <b>Your Key</b>\n\n"
                f"🆔 <code>{payment_id}</code>\n"
                f"🎮 {payment['game']}\n"
                f"📅 {payment['plan_label']}\n\n"
                f"🔐 <code>{key_value}</code>"
            ),
            parse_mode="HTML",
        )
        payment["key"] = key_value
        payment["key_sent"] = True
        save_payments()
        await update.message.reply_text(f"✅ Key sent for {payment_id}")
    except Exception as e:
        await update.message.reply_text(f"❌ {e}")


async def cmd_pending(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    pending = [(pid, p) for pid, p in payments.items() if p["status"] == "pending"]
    if not pending:
        await update.message.reply_text("✅ No pending payments")
        return

    text = "⏳ <b>Pending Payments:</b>\n\n"
    for pid, p in pending:
        text += (
            f"<code>{pid}</code> — @{p['username']}\n"
            f"  {p['game']} / {p['plan_label']} / ₹{p['amount']}\n\n"
        )
    await update.message.reply_text(text, parse_mode="HTML")


async def cmd_mykey(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = ""

    sub = get_active_subscription(user_id)
    if sub:
        time_left = format_time_remaining(sub["expires_at"])
        text += (
            f"🎁 <b>Active Subscription</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📅 Plan: <b>{sub['plan_label']}</b>\n"
            f"⏳ Remaining: <b>{time_left}</b>\n"
            f"🔐 Key: <code>{sub.get('key', 'N/A')}</code>\n\n"
        )

    user_payments = [
        (pid, p) for pid, p in payments.items()
        if p["user_id"] == user_id and p["status"] == "approved"
    ]

    if not user_payments and not sub:
        await update.message.reply_text("❌ Aapki koi approved payment nahi hai.")
        return

    if user_payments:
        text += "🔑 <b>Your Payments:</b>\n\n"
        for pid, p in user_payments:
            text += (
                f"🆔 <code>{pid}</code> — {p['game']}\n"
                f"📅 {p['plan_label']}\n"
                f"🔐 <code>{p.get('key', 'N/A')}</code>\n\n"
            )

    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /alert (Broadcast) ----------------
async def cmd_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin alert mail sab users ko bheje — voice + text with random chance."""
    user_id = update.effective_user.id

    if ADMIN_ID and user_id != ADMIN_ID:
        await update.message.reply_text("❌ Yeh command sirf admin ke liye hai.")
        return

    text = update.message.text
    parts = text.split(None, 1)

    if len(parts) < 2 or not parts[1].strip():
        voice_id = get_alert_voice_id()
        voice_status = "✅ Set" if voice_id else "❌ Not set"
        chance = alert_voice.get("chance", 50)
        await update.message.reply_text(
            f"📢 <b>Alert Mail Bhejo</b>\n\n"
            f"Usage:\n"
            f"<code>/alert &lt;your message&gt;</code>\n\n"
            f"🎤 <b>Voice:</b> {voice_status}\n"
            f"🎲 <b>Voice chance:</b> {chance}%\n\n"
            f"• Voice set: voice note bhejo caption <code>/savealertvoice</code>\n"
            f"• Voice remove: <code>/removealertvoice</code>\n"
            f"• Chance set: <code>/voicechance &lt;0-100&gt;</code>\n\n"
            f"Example:\n"
            f"<code>/alert Server maintenance 10 PM se 11 PM tak!</code>",
            parse_mode="HTML"
        )
        return

    alert_msg = parts[1].strip()

    if not all_users:
        await update.message.reply_text(
            "❌ Koi user registered nahi hai abhi tak.\n"
            "Jab log /start karenge tabhi list mein aayenge."
        )
        return

    voice_id = get_alert_voice_id()
    chance = alert_voice.get("chance", 50)

    # 🎲 Random decision
    if voice_id and should_send_voice():
        has_voice = True
        delivery_mode = f"🎤 Voice + 📝 Text ({chance}% chance)"
    else:
        has_voice = False
        if voice_id:
            delivery_mode = f"📝 Text only (voice rolled out — {chance}% chance)"
        else:
            delivery_mode = "📝 Text only (voice not set)"

    confirm = await update.message.reply_text(
        f"📤 <b>Sending alert to {len(all_users)} users...</b>\n"
        f"Mode: {delivery_mode}\n\n"
        f"⏳ Please wait, yeh thoda time lega.",
        parse_mode="HTML"
    )

    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")
    full_text = (
        f"🚨 <b>ALERT MAIL</b> 🚨\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"{alert_msg}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📢 <b>VIP CORE Official</b>\n"
        f"🕐 {timestamp}"
    )
    voice_short_caption = f"🚨 ALERT MAIL — 🕐 {timestamp}"

    success = 0
    failed = 0
    blocked = []

    for uid in list(all_users):
        try:
            if has_voice and len(full_text) <= 1024:
                await context.bot.send_voice(
                    chat_id=uid,
                    voice=voice_id,
                    caption=full_text,
                    parse_mode="HTML",
                )
            elif has_voice:
                try:
                    await context.bot.send_voice(
                        chat_id=uid,
                        voice=voice_id,
                        caption=voice_short_caption,
                    )
                except Exception as ve:
                    logger.warning(f"Voice failed for {uid}: {ve}")
                await context.bot.send_message(
                    chat_id=uid,
                    text=full_text,
                    parse_mode="HTML",
                )
            else:
                await context.bot.send_message(
                    chat_id=uid,
                    text=full_text,
                    parse_mode="HTML",
                )
            success += 1
        except Exception as e:
            err = str(e).lower()
            if "blocked" in err or "chat not found" in err or "user is deactivated" in err:
                blocked.append(uid)
                all_users.discard(uid)
            failed += 1
            logger.warning(f"Alert failed for {uid}: {e}")

        delay = 2 if has_voice else 1
        if success % 30 == 0 and success > 0:
            await asyncio.sleep(delay)

    if blocked:
        save_users()

    await confirm.edit_text(
        f"✅ <b>Alert Mail Sent!</b>\n\n"
        f"📤 Success: <b>{success}</b>\n"
        f"❌ Failed: <b>{failed}</b>\n"
        f"🚫 Blocked/Cleanup: <b>{len(blocked)}</b>\n"
        f"👥 Total Users: <b>{len(all_users)}</b>\n"
        f"🎤 Voice: {'✅ Yes' if has_voice else '❌ No'}\n\n"
        f"📝 <b>Message:</b>\n<i>{alert_msg[:200]}</i>",
        parse_mode="HTML"
    )


async def cmd_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    active_subs = sum(1 for s in subscriptions.values()
                      if datetime.fromisoformat(s["expires_at"]) > datetime.now())

    await update.message.reply_text(
        f"👥 <b>Total Registered Users:</b> <code>{len(all_users)}</code>\n"
        f"🎁 <b>Active Subscriptions:</b> <code>{active_subs}</code>",
        parse_mode="HTML"
    )


# ---------------- /savealertvoice ----------------
async def cmd_save_alert_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    msg = update.message
    target = msg.reply_to_message if msg.reply_to_message else msg

    voice_obj = target.voice or target.audio
    if not voice_obj:
        await msg.reply_text(
            "❌ <b>Voice Note Bhejo</b>\n\n"
            "Do tarike:\n"
            "1️⃣ Voice note bhejo caption <code>/savealertvoice</code> ke saath\n"
            "2️⃣ Voice note pe reply karke <code>/savealertvoice</code> bhejo",
            parse_mode="HTML"
        )
        return

    duration = getattr(voice_obj, "duration", 0)
    file_id = voice_obj.file_id

    alert_voice["file_id"] = file_id
    save_alert_voice()

    await msg.reply_text(
        f"✅ <b>Alert Voice Saved!</b>\n\n"
        f"📊 Duration: {duration}s\n"
        f"🔑 <code>{file_id}</code>\n\n"
        f"✨ Ab <code>/alert &lt;message&gt;</code> bhejne pe voice + text dono jayega!",
        parse_mode="HTML"
    )


# ---------------- /removealertvoice ----------------
async def cmd_remove_alert_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    alert_voice["file_id"] = None
    save_alert_voice()

    await update.message.reply_text(
        "✅ Alert voice removed!\n"
        "Ab alerts sirf text mein jayenge."
    )


# ---------------- /voicechance ----------------
async def cmd_voice_chance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    parts = update.message.text.split()
    current = alert_voice.get("chance", 50)

    if len(parts) < 2:
        await update.message.reply_text(
            f"🎲 <b>Alert Voice Chance</b>\n\n"
            f"Current: <b>{current}%</b>\n"
            f"→ Har alert pe {current}% chance voice jayega\n\n"
            f"<b>Change karne ke liye:</b>\n"
            f"<code>/voicechance &lt;0-100&gt;</code>\n\n"
            f"Examples:\n"
            f"• <code>/voicechance 100</code> → Hamesha voice\n"
            f"• <code>/voicechance 50</code> → 50% chance (default)\n"
            f"• <code>/voicechance 30</code> → 30% chance\n"
            f"• <code>/voicechance 0</code> → Voice hamesha OFF",
            parse_mode="HTML"
        )
        return

    try:
        new_chance = int(parts[1])
        if not 0 <= new_chance <= 100:
            raise ValueError()
    except ValueError:
        await update.message.reply_text(
            "❌ Invalid number. 0 se 100 ke beech likho.\n"
            "Example: <code>/voicechance 50</code>",
            parse_mode="HTML"
        )
        return

    alert_voice["chance"] = new_chance
    save_alert_voice()

    if new_chance == 0:
        mode = "Voice hamesha OFF 🔇"
    elif new_chance == 100:
        mode = "Voice hamesha ON 🔊"
    else:
        mode = f"{new_chance}% chance voice 🎲"

    await update.message.reply_text(
        f"✅ <b>Voice chance updated!</b>\n\n"
        f"🎲 New setting: <b>{new_chance}%</b>\n"
        f"📢 {mode}",
        parse_mode="HTML"
    )


# ---------------- /grant (Manual Paid Access) ----------------
async def cmd_grant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id

    if ADMIN_ID and admin_id != ADMIN_ID:
        await update.message.reply_text("❌ Sirf admin yeh command use kar sakta hai.")
        return

    parts = update.message.text.split()
    reply_msg = update.message.reply_to_message

    if reply_msg and reply_msg.from_user:
        if len(parts) < 3:
            await update.message.reply_text(
                "📝 <b>Usage (reply method):</b>\n"
                "User ke message pe reply karke:\n"
                "<code>/grant &lt;GAME&gt; &lt;PLAN&gt;</code>\n\n"
                "Example: <code>/grant BGMI p_30d</code>\n\n"
                "📝 <b>Usage (user_id method):</b>\n"
                "<code>/grant &lt;USER_ID&gt; &lt;GAME&gt; &lt;PLAN&gt;</code>\n\n"
                "Example: <code>/grant 684654367 BGMI p_30d</code>\n\n"
                "🎮 <b>Games:</b> BGMI, BGMI_AIR, PUBG_GLOBAL, BGMI_KR\n"
                "📅 <b>Plans:</b> p_12h, p_1d, p_3d, p_7d, p_14d, p_30d, p_60d",
                parse_mode="HTML"
            )
            return

        target_id = reply_msg.from_user.id
        target_username = reply_msg.from_user.username or reply_msg.from_user.first_name or str(target_id)
        game = parts[1].upper()
        plan_key = parts[2].lower()
    else:
        if len(parts) < 4:
            await update.message.reply_text(
                "❌ Usage: <code>/grant &lt;user_id&gt; &lt;game&gt; &lt;plan&gt;</code>\n\n"
                "Example: <code>/grant 684654367 BGMI p_30d</code>\n\n"
                "Ya user ke message pe reply karke:\n"
                "<code>/grant &lt;game&gt; &lt;plan&gt;</code>",
                parse_mode="HTML"
            )
            return

        try:
            target_id = int(parts[1])
        except ValueError:
            await update.message.reply_text("❌ User ID number hona chahiye")
            return

        target_username = str(target_id)
        game = parts[2].upper()
        plan_key = parts[3].lower()

    if game not in PAID_FILES:
        await update.message.reply_text(
            f"❌ Invalid game: <code>{game}</code>\n"
            f"Valid: {', '.join(PAID_FILES.keys())}",
            parse_mode="HTML"
        )
        return

    plan = PAYMENT_PLANS.get(plan_key)
    if not plan:
        await update.message.reply_text(
            f"❌ Invalid plan: <code>{plan_key}</code>\n"
            f"Valid: {', '.join(PAYMENT_PLANS.keys())}",
            parse_mode="HTML"
        )
        return

    payment_id = generate_payment_id()
    auto_key = generate_key(game, plan_key)

    payments[payment_id] = {
        "user_id": target_id,
        "username": target_username,
        "game": game,
        "plan_key": plan_key,
        "plan_label": plan["label"],
        "amount": 0,
        "status": "approved",
        "key": auto_key,
        "key_sent": True,
        "granted_by_admin": True,
        "created_at": datetime.now().isoformat(),
    }
    save_payments()

    create_subscription(target_id, plan_key, plan["label"], key_value=auto_key)
    time_left = format_time_remaining(subscriptions[str(target_id)]["expires_at"])

    await update.message.reply_text(
        f"✅ <b>Access Granted!</b>\n\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"🎮 Game: <b>{game}</b>\n"
        f"📅 Plan: <b>{plan['label']}</b>\n"
        f"🆔 Payment ID: <code>{payment_id}</code>\n"
        f"🔑 Key: <code>{auto_key}</code>\n"
        f"⏳ Valid for: <b>{time_left}</b>\n\n"
        f"📤 Delivering to user...",
        parse_mode="HTML"
    )

    delivered = []

    vid = VIDEOS.get(game)
    if vid and not vid.startswith("PLACEHOLDER"):
        try:
            await context.bot.send_video(
                chat_id=target_id, video=vid,
                caption=f"🎬 <b>{game}</b> — Steps Video",
                parse_mode="HTML",
            )
            delivered.append("video")
        except Exception as e:
            logger.error(f"grant video: {e}")

    file_id = PAID_FILES.get(game)
    if file_id and not file_id.startswith("PLACEHOLDER"):
        try:
            vip_prefix = (
                f"<b>🎁 BONUS ACCESS — {plan['label']}</b>\n"
                f"🆔 <code>{payment_id}</code>\n"
                f"⏳ Valid for: <b>{time_left}</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n\n"
            )
            await context.bot.send_document(
                chat_id=target_id,
                document=file_id,
                caption=get_pak_caption(game, prefix=vip_prefix),
                parse_mode="HTML",
            )
            delivered.append("file")
        except Exception as e:
            logger.error(f"grant file: {e}")

    try:
        await context.bot.send_message(
            chat_id=target_id,
            text=(
                f"🎉 <b>Special Access Granted!</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n\n"
                f"🆔 <code>{payment_id}</code>\n"
                f"🎮 {game}\n"
                f"📅 {plan['label']}\n"
                f"⏳ Valid for: <b>{time_left}</b>\n\n"
                f"🔐 <b>Your Key:</b>\n"
                f"<code>{auto_key}</code>\n\n"
                f"✨ Ab aap <b>sabhi games</b> ke paid files access kar sakte hain!\n"
                f"📌 Key save kar lo!",
            ),
            parse_mode="HTML",
        )
        delivered.append("key")
    except Exception as e:
        logger.error(f"grant key: {e}")

    await update.message.reply_text(
        f"✅ Delivered: {', '.join(delivered) if delivered else '❌ nothing'}"
    )


# ---------------- /revoke (Remove Access) ----------------
async def cmd_revoke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id
    if ADMIN_ID and admin_id != ADMIN_ID:
        return

    parts = update.message.text.split()
    if len(parts) < 2:
        await update.message.reply_text(
            "Usage: <code>/revoke &lt;payment_id&gt;</code>\n"
            "Example: <code>/revoke P0001</code>\n\n"
            "Ya user ID se: <code>/revoke user &lt;user_id&gt;</code>",
            parse_mode="HTML"
        )
        return

    if parts[1].lower() == "user" and len(parts) >= 3:
        try:
            uid = int(parts[2])
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID")
            return

        if str(uid) in subscriptions:
            del subscriptions[str(uid)]
            save_subscriptions()
            await update.message.reply_text(f"✅ Subscription removed for <code>{uid}</code>", parse_mode="HTML")
            try:
                await context.bot.send_message(
                    chat_id=uid,
                    text="❌ <b>Your VIP Access Revoked</b>\n\nAdmin se contact karein.",
                    parse_mode="HTML",
                )
            except Exception:
                pass
        else:
            await update.message.reply_text(f"❌ No active subscription for {uid}")
        return

    payment_id = parts[1].strip().upper()
    payment = payments.get(payment_id)

    if not payment:
        await update.message.reply_text(f"❌ {payment_id} not found")
        return

    if payment["status"] == "revoked":
        await update.message.reply_text("⚠️ Already revoked")
        return

    payment["status"] = "revoked"
    save_payments()

    if str(payment["user_id"]) in subscriptions:
        del subscriptions[str(payment["user_id"])]
        save_subscriptions()
        logger.info(f"Subscription removed for {payment['user_id']}")

    await update.message.reply_text(
        f"✅ Revoked: <code>{payment_id}</code>\n"
        f"👤 <code>{payment['user_id']}</code>\n"
        f"🎮 {payment['game']} — {payment['plan_label']}",
        parse_mode="HTML"
    )

    try:
        await context.bot.send_message(
            chat_id=payment["user_id"],
            text=(
                f"❌ <b>Your VIP Access Revoked</b>\n\n"
                f"🆔 <code>{payment_id}</code>\n"
                f"🎮 {payment['game']}\n"
                f"📅 {payment['plan_label']}\n\n"
                f"Admin se contact karein."
            ),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.error(f"revoke notify: {e}")


# ---------------- /granted (List Granted Users) ----------------
async def cmd_granted(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    granted = [
        (pid, p) for pid, p in payments.items()
        if p.get("granted_by_admin") and p["status"] == "approved"
    ]

    if not granted:
        await update.message.reply_text("✅ Koi granted access nahi hai")
        return

    text = "🎁 <b>Granted Access:</b>\n\n"
    for pid, p in granted:
        sub = subscriptions.get(str(p["user_id"]))
        status = "✅ Active" if sub else "❌ Expired"
        time_left = format_time_remaining(sub["expires_at"]) if sub else "-"
        text += (
            f"<code>{pid}</code> — @{p['username']} (<code>{p['user_id']}</code>)\n"
            f"  {p['game']} / {p['plan_label']} / {status} ({time_left})\n\n"
        )
    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /subs (List Active Subscriptions) ----------------
async def cmd_subs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    active = []
    for uid, sub in subscriptions.items():
        try:
            expires = datetime.fromisoformat(sub["expires_at"])
            if expires > datetime.now():
                active.append((uid, sub))
        except Exception:
            pass

    if not active:
        await update.message.reply_text("✅ Koi active subscription nahi hai")
        return

    text = "🎁 <b>Active Subscriptions:</b>\n\n"
    for uid, sub in active:
        time_left = format_time_remaining(sub["expires_at"])
        text += (
            f"👤 <code>{uid}</code>\n"
            f"  📅 {sub['plan_label']} — ⏳ {time_left}\n"
            f"  🔐 <code>{sub.get('key', 'N/A')}</code>\n\n"
        )
    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /save ----------------
async def capture_file_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return

    msg = update.message
    obj, kind = None, None
    if msg.document: obj, kind = msg.document, "DOCUMENT"
    elif msg.video:  obj, kind = msg.video, "VIDEO"
    elif msg.photo:  obj, kind = msg.photo[-1], "PHOTO"
    elif msg.animation: obj, kind = msg.animation, "ANIMATION"

    if not obj:
        return

    size = getattr(obj, "file_size", 0) / 1024 / 1024
    name = getattr(obj, "file_name", "N/A")

    await msg.reply_text(
        f"✅ <b>{kind} ID</b>\n\n"
        f"📄 <code>{name}</code>\n"
        f"📊 {size:.2f} MB\n\n"
        f"🔑 <code>{obj.file_id}</code>",
        parse_mode="HTML",
    )


# ---------------- BOT COMMAND MENU ----------------
async def setup_commands(app):
    from telegram import BotCommand, BotCommandScopeChat, BotCommandScopeDefault

    user_commands = [
        BotCommand("start", "Bot start karein"),
        BotCommand("mykey", "Apni subscription aur keys dekhein"),
    ]

    admin_commands = [
        BotCommand("start", "Bot start karein"),
        BotCommand("mykey", "Apni subscription aur keys"),
        BotCommand("key", "Manual key bhejo — /key P0001 ABCD"),
        BotCommand("pending", "Pending payments dekho"),
        BotCommand("alert", "Broadcast — /alert message"),
        BotCommand("users", "Users aur subs count"),
        BotCommand("save", "File/Video ID capture"),
        BotCommand("savealertvoice", "Alert voice save karo"),
        BotCommand("removealertvoice", "Alert voice remove karo"),
        BotCommand("voicechance", "Alert voice chance — 0-100%"),
        BotCommand("grant", "Paid access do — /grant ID GAME PLAN"),
        BotCommand("revoke", "Access revoke karo — /revoke P0001"),
        BotCommand("granted", "Granted users list"),
        BotCommand("subs", "Active subscriptions list"),
    ]

    try:
        await app.bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())
        logger.info(f"✅ {len(user_commands)} user commands set")

        if ADMIN_ID:
            await app.bot.set_my_commands(
                admin_commands,
                scope=BotCommandScopeChat(chat_id=ADMIN_ID)
            )
            logger.info(f"✅ {len(admin_commands)} admin commands set for {ADMIN_ID}")
    except Exception as e:
        logger.error(f"set_my_commands failed: {e}")


# ---------------- MAIN ----------------
def main():
    if not BOT_TOKEN:
        raise SystemExit("❌ BOT_TOKEN missing!")
    if not ADMIN_ID:
        logger.warning("⚠️ ADMIN_ID missing — payment approval nahi hoga!")

    app = Application.builder().token(BOT_TOKEN).post_init(setup_commands).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("key", cmd_key))
    app.add_handler(CommandHandler("pending", cmd_pending))
    app.add_handler(CommandHandler("mykey", cmd_mykey))
    app.add_handler(CommandHandler("alert", cmd_alert))
    app.add_handler(CommandHandler("users", cmd_users))
    app.add_handler(CommandHandler("savealertvoice", cmd_save_alert_voice))
    app.add_handler(CommandHandler("removealertvoice", cmd_remove_alert_voice))
    app.add_handler(CommandHandler("voicechance", cmd_voice_chance))
    app.add_handler(CommandHandler("grant", cmd_grant))
    app.add_handler(CommandHandler("revoke", cmd_revoke))
    app.add_handler(CommandHandler("granted", cmd_granted))
    app.add_handler(CommandHandler("subs", cmd_subs))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_handler(MessageHandler(
        (filters.Document.ALL | filters.VIDEO | filters.PHOTO) &
        filters.CaptionRegex(r"(?i)^/save"),
        capture_file_id,
    ))

    app.add_handler(MessageHandler(
        (filters.VOICE | filters.AUDIO) &
        filters.CaptionRegex(r"(?i)^/savealertvoice"),
        cmd_save_alert_voice,
    ))

    app.add_handler(MessageHandler(
        filters.PHOTO | filters.Document.IMAGE,
        handle_screenshot,
    ))

    app.add_error_handler(error_handler)

    logger.info("🤖 Bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
