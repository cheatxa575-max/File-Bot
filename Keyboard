import os
import json
import logging
import secrets
import string
import asyncio
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)
from html import escape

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
    "BGMI":        "BQACAgUAAxkBAAIIf2szCvWXiEgUthssp2dw0zMH7PAzAAK1JAACe36ZVZcgUID9kh43PQQ",
    "BGMI_AIR":    "BQACAgUAAxkBAAIIhGszDOeBEwHXx1CBI3MpPcQcHyBDAAK8JAACe36ZVXQ_thQwSsxwPQQ",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAIH42svFJ9VgJ1jaoFYFKQzRzaC1jVfAAKeIwACE395VS0046dtR_JAPQQ-WUt3uo1oAAJdIgACYbtQVdCpCyyqenCwPQQ",
    "BGMI_KR":     "BQACAgUAAxkBAAIH52svFSscemcfC9BSwXZz5V1widnrAAKfIwACE395VXkKLQ18lAACPQQ",
}

PAID_FILES = {
    "BGMI":        "BQACAgUAAxkBAAIIfWszCjQUew-ERq0Q9w7MhewwNBT3AAKyJAACe36ZVRCxb3fCWbwfPQQ",
    "BGMI_AIR":    "BQACAgUAAxkBAAIIgmszDDrr0aX8yo8PnWrqLoXAkLRfAAK5JAACe36ZVcLyBQHwRgu6PQQ",
    "PUBG_GLOBAL": "BQACAgUAAxkBAAIH4WsvFCjvpJYDS4WnSL41h-S7bcSHAAKdIwACE395VURpSDQ0aEQlPQQ",
    "BGMI_KR":     "BQACAgUAAxkBAAIH6WsvFWEg5sXcU5mxHjItYGYtsqpSAAKhIwACE395VTiltX9uDj19PQQ",
}

# Separate tutorial videos for Public and VIP access.
# Existing video IDs are kept as PUBLIC tutorial videos.
PUBLIC_VIDEOS = {
    "BGMI":        "BAACAgUAAxkBAAIFpWsmiBcQLO8nOlLHjH79ezke7MQQAALKJAACQ9c5VfAPZK1u2VmwPQQ",
    "BGMI_AIR":    "BAACAgUAAxkBAAIF9WsoDnmEY83ORVKVZd3vRFvIxaCdAAIeJQACqrJBVZrWarbnrfJSPQQ",
    "PUBG_GLOBAL": "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
    "BGMI_KR":     "BAACAgUAAxkBAANOax5edPpANBHgVX5KBGgGTqeZK6oAAoQmAAIxcflUheQVJJCblCM9BA",
}

# Add each game's separate VIP tutorial video file_id here.
# Leave empty until the VIP video for that game is supplied.
VIP_VIDEOS = {
    "BGMI":        "BAACAgUAAyEFAAMBCFP3sQACAmdrJoLY0jLXlSqodMO5eb0HwRWLUQACRCYAAoVeMFUSriu6bny5zj0E",
    "BGMI_AIR":    "BAACAgUAAxkBAAIF9WsoDnmEY83ORVKVZd3vRFvIxaCdAAIeJQACqrJBVZrWarbnrfJSPQQ",
    "PUBG_GLOBAL": "",
    "BGMI_KR":     "",
}

GAME_TITLES = {
    "BGMI":        "BGMI OFFICIAL PUBLIC PAK V14",
    "BGMI_AIR":    "BGMI AIR OFFICIAL PUBLIC PAK V14",
    "PUBG_GLOBAL": "PUBG GLOBAL OFFICIAL PUBLIC PAK V12",
    "BGMI_KR":     "BGMI KR OFFICIAL PUBLIC PAK V12",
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

# Manual availability controls: True = customers can buy, False = show OFF.
# Change these values whenever you want; this does not delete existing subscriptions.
PLAN_ENABLED = {
    "p_12h": True,
    "p_1d": True,
    "p_3d": True,
    "p_7d": True,
    "p_14d": True,
    "p_30d": True,
    "p_60d": False,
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


# ---------------- USER STORAGE ----------------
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


# ---------------- COUPON STORAGE ----------------
COUPONS_FILE = "coupons.json"

def load_coupons():
    try:
        if os.path.exists(COUPONS_FILE):
            with open(COUPONS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load coupons: {e}")
    return {}

def save_coupons():
    try:
        with open(COUPONS_FILE, "w") as f:
            json.dump(coupons, f, indent=2)
    except Exception as e:
        logger.error(f"save coupons: {e}")

coupons = load_coupons()  # { "SAVE20": {"discount": 20, "uses_left": 100, "created_by": 123} }


# ---------------- REFERRAL STORAGE ----------------
REFERRALS_FILE = "referrals.json"
REFERRAL_REWARD_RUPEES = 20

def load_referrals():
    try:
        if os.path.exists(REFERRALS_FILE):
            with open(REFERRALS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load referrals: {e}")
    return {}

def save_referrals():
    try:
        with open(REFERRALS_FILE, "w") as f:
            json.dump(referrals, f, indent=2)
    except Exception as e:
        logger.error(f"save referrals: {e}")

referrals = load_referrals()
# { "user_id": {"code": "ABC123", "referred_users": [list], "discount_balance": 0} }

def get_or_create_referral(user_id):
    uid = str(user_id)
    if uid not in referrals:
        code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
        referrals[uid] = {
            "code": code,
            "referred_users": [],
            "wallet_balance": 0,
            "created_at": datetime.now().isoformat(),
        }
    # Migrate old records without treating legacy percentage discounts as rupees.
    referrals[uid].setdefault("referred_users", [])
    referrals[uid].setdefault("wallet_balance", 0)
    save_referrals()
    return referrals[uid]

def find_referrer_by_code(code):
    code = code.upper()
    for uid, data in referrals.items():
        if data["code"] == code:
            return uid, data
    return None, None


# ---------------- TICKETS STORAGE ----------------
TICKETS_FILE = "tickets.json"

def load_tickets():
    try:
        if os.path.exists(TICKETS_FILE):
            with open(TICKETS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load tickets: {e}")
    return {}

def save_tickets():
    try:
        with open(TICKETS_FILE, "w") as f:
            json.dump(tickets, f, indent=2)
    except Exception as e:
        logger.error(f"save tickets: {e}")

tickets = load_tickets()

def generate_ticket_id():
    max_n = 0
    for k in tickets.keys():
        if k.startswith("T") and k[1:].isdigit():
            max_n = max(max_n, int(k[1:]))
    return f"T{max_n + 1:04d}"


# ---------------- ACTIVITY LOG ----------------
ACTIVITY_FILE = "activity.json"

def load_activity():
    try:
        if os.path.exists(ACTIVITY_FILE):
            with open(ACTIVITY_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load activity: {e}")
    return []

def save_activity():
    try:
        with open(ACTIVITY_FILE, "w") as f:
            json.dump(activity_log, f, indent=2)
    except Exception as e:
        logger.error(f"save activity: {e}")

activity_log = load_activity()  # list of {admin, action, details, time}

def log_admin(admin_id, action, details=""):
    activity_log.append({
        "admin": admin_id,
        "action": action,
        "details": details,
        "time": datetime.now().isoformat(),
    })
    # Keep only last 500 entries
    if len(activity_log) > 500:
        activity_log[:] = activity_log[-500:]
    save_activity()


# ---------------- BANS ----------------
BANS_FILE = "bans.json"

def load_bans():
    try:
        if os.path.exists(BANS_FILE):
            with open(BANS_FILE, "r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"load bans: {e}")
    return {}

def save_bans():
    try:
        with open(BANS_FILE, "w") as f:
            json.dump(banned_users, f, indent=2)
    except Exception as e:
        logger.error(f"save bans: {e}")

banned_users = load_bans()  # { "user_id": {"reason": ..., "banned_at": ...} }

def is_banned(user_id):
    return str(user_id) in banned_users


# ---------------- RATE LIMITING ----------------
user_rate = {}  # { user_id: {"count": 0, "reset": timestamp, "violations": 0} }

def check_rate_limit(user_id, max_per_min=30):
    """True = allowed, False = rate limited."""
    now = time.time()
    uid = str(user_id)
    if uid not in user_rate:
        user_rate[uid] = {"count": 0, "reset": now + 60, "violations": 0}
    data = user_rate[uid]
    if now > data["reset"]:
        data["count"] = 0
        data["reset"] = now + 60
    data["count"] += 1
    if data["count"] > max_per_min:
        data["violations"] += 1
        if data["violations"] >= 3:
            # Auto-ban
            banned_users[uid] = {
                "reason": "Auto-banned: spam",
                "banned_at": datetime.now().isoformat(),
            }
            save_bans()
            logger.warning(f"Auto-banned {uid} for spam")
        return False
    return True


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

if "chance" not in alert_voice:
    alert_voice["chance"] = 50
    save_alert_voice()

def should_send_voice():
    chance = alert_voice.get("chance", 50)
    if chance <= 0:
        return False
    if chance >= 100:
        return True
    return secrets.randbelow(100) < chance

def get_alert_voice_id():
    runtime = alert_voice.get("file_id")
    if runtime and not runtime.startswith("PLACEHOLDER"):
        return runtime
    if ALERT_VOICE_FILE_ID and not ALERT_VOICE_FILE_ID.startswith("PLACEHOLDER"):
        return ALERT_VOICE_FILE_ID
    return None


# ---------------- MASTER KEY STORAGE (Free Server) ----------------
MASTER_KEY_FILE = "master_key.json"

def load_master_key():
    try:
        if os.path.exists(MASTER_KEY_FILE):
            with open(MASTER_KEY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, dict) else {}
    except Exception as e:
        logger.error(f"load master key: {e}")
    return {}

def save_master_key():
    try:
        with open(MASTER_KEY_FILE, "w", encoding="utf-8") as f:
            json.dump(master_key_data, f, indent=2)
    except Exception as e:
        logger.error(f"save master key: {e}")
        raise

master_key_data = load_master_key()

def get_master_key():
    """Return the master key configured by the admin."""
    return master_key_data.get("key")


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
            with open(SUBSCRIPTIONS_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
                if not isinstance(raw, dict):
                    return {}
                # Migrate legacy one-subscription-per-user records only when the
                # matching approved payment identifies the exact game.
                migrated = {}
                for stored_id, sub in raw.items():
                    if not isinstance(sub, dict):
                        continue
                    game = sub.get("game")
                    uid = str(sub.get("user_id", stored_id.split("|", 1)[0]))
                    if not game:
                        matching = [
                            pay for pay in payments.values()
                            if str(pay.get("user_id")) == uid
                            and pay.get("status") == "approved"
                            and pay.get("key") == sub.get("key")
                            and pay.get("game") in PAID_FILES
                        ]
                        if matching:
                            game = matching[-1].get("game")
                        else:
                            # Do not silently convert an old global VIP record
                            # into access for every game.
                            continue
                    migrated[f"{uid}|{game}"] = {**sub, "user_id": int(uid), "game": game}
                return migrated
    except Exception as e:
        logger.error(f"load subscriptions: {e}")
    return {}


def save_subscriptions():
    try:
        with open(SUBSCRIPTIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(subscriptions, f, indent=2)
    except Exception as e:
        logger.error(f"save subscriptions: {e}")
        raise


subscriptions = load_subscriptions()


def subscription_id(user_id, game):
    return f"{int(user_id)}|{game}"


def get_active_subscription(user_id, game):
    key = subscription_id(user_id, game)
    sub = subscriptions.get(key)
    if not sub:
        return None
    try:
        expires = datetime.fromisoformat(sub["expires_at"])
        if expires <= datetime.now():
            subscriptions.pop(key, None)
            save_subscriptions()
            return None
        return sub
    except Exception as e:
        logger.error(f"subscription check error: {e}")
        return None


def get_all_active_subscriptions(user_id):
    active = []
    for sub in list(subscriptions.values()):
        if int(sub.get("user_id", 0)) != int(user_id):
            continue
        game = sub.get("game")
        if game and get_active_subscription(user_id, game):
            active.append(subscriptions[subscription_id(user_id, game)])
    return sorted(active, key=lambda item: item.get("game", ""))


def create_subscription(user_id, game, plan_key, plan_label, key_value=None):
    if game not in PAID_FILES:
        raise ValueError("Invalid game for subscription")
    duration = PLAN_DURATIONS.get(plan_key, 0)
    if duration <= 0:
        return None
    now = datetime.now()
    storage_key = subscription_id(user_id, game)
    existing = subscriptions.get(storage_key)
    if existing:
        try:
            old_expires = datetime.fromisoformat(existing["expires_at"])
            if old_expires > now:
                now = old_expires
        except Exception:
            pass
    expires = now + timedelta(seconds=duration)
    subscriptions[storage_key] = {
        "user_id": int(user_id),
        "game": game,
        "plan_key": plan_key,
        "plan_label": plan_label,
        "key": key_value or (existing.get("key") if existing else None),
        "started_at": datetime.now().isoformat(),
        "expires_at": expires.isoformat(),
        "duration_seconds": duration,
    }
    save_subscriptions()
    return subscriptions[storage_key]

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
    existing_keys = {p.get("key") for p in payments.values() if p.get("key")}
    existing_keys.update(sub.get("key") for sub in subscriptions.values() if sub.get("key"))
    while True:
        part1 = ''.join(secrets.choice(alphabet) for _ in range(4))
        part2 = ''.join(secrets.choice(alphabet) for _ in range(4))
        new_key = f"{game_short}-{plan_short}-{part1}-{part2}"
        if new_key not in existing_keys:
            return new_key


# ---------------- MEMBERSHIP CHECK ----------------
async def is_member(user_id, context):
    channels = [FORCE_CHANNEL, SHADOW_CHAT_CHANNEL, FEEDBACK_CHANNEL]
    # All three configured channels are required; missing configuration fails closed.
    if not all(channels):
        logger.error("All three membership channels must be configured")
        return False
    for chat in channels:
        try:
            member = await context.bot.get_chat_member(chat_id=chat, user_id=user_id)
            ok = member.status in ("creator", "administrator", "member")
            if not ok and member.status == "restricted" and getattr(member, "is_member", False):
                ok = True
            if not ok:
                return False
        except Exception as e:
            logger.error(f"membership check error for {chat}: {e}")
            return False
    return True


async def credit_verified_referral(user_id, context):
    """Credit a referrer once, only after the referred user verifies all channels."""
    uid = str(user_id)
    record = referrals.get(uid, {})
    referrer_id = record.get("referred_by")
    if not referrer_id or record.get("referral_rewarded"):
        return False
    referrer = referrals.get(str(referrer_id))
    if not referrer or uid in set(map(str, referrer.get("referred_users", []))):
        record["referral_rewarded"] = True
        save_referrals()
        return False
    if str(referrer_id) == uid:
        return False
    referrer.setdefault("referred_users", []).append(uid)
    referrer["wallet_balance"] = int(referrer.get("wallet_balance", 0)) + REFERRAL_REWARD_RUPEES
    record["referral_rewarded"] = True
    save_referrals()
    try:
        await context.bot.send_message(
            chat_id=int(referrer_id),
            text=f"🎉 Referral verified! ₹{REFERRAL_REWARD_RUPEES} wallet credit added. Your balance: ₹{referrer['wallet_balance']}"
        )
    except Exception as e:
        logger.warning(f"Referral notification failed: {e}")
    return True


# ---------------- KEYBOARDS ----------------
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛍️ BUY NOW", callback_data="buy:menu")],
        [
            InlineKeyboardButton("🔑 MY KEYS", callback_data="mykey:show"),
            InlineKeyboardButton("👤 MY ACCOUNT", callback_data="account:show"),
        ],
        [InlineKeyboardButton("📖 HOW TO BUY", callback_data="howtobuy:show")],
        [InlineKeyboardButton("🎧 HELP & SUPPORT", callback_data="support:start")],
    ])

def game_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 BGMI", callback_data="game:BGMI"),
         InlineKeyboardButton("🎮 BGMI AIR", callback_data="game:BGMI_AIR")],
        [InlineKeyboardButton("🌐 PUBG GLOBAL", callback_data="game:PUBG_GLOBAL")],
        [InlineKeyboardButton("🇰🇷 BGMI KR", callback_data="game:BGMI_KR")],
        [InlineKeyboardButton("🔑 My Key", callback_data="mykey:show"),
         InlineKeyboardButton("🏠 Home", callback_data="home:main")],
        [InlineKeyboardButton("🎁 More Options", callback_data="more:menu")],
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
        [InlineKeyboardButton("🟢 Public Server (FREE)", callback_data=f"free:{game}")],
        [InlineKeyboardButton("🔵 Paid Server (VIP)", callback_data=f"paid:{game}")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")],
        [InlineKeyboardButton("🏠 Home", callback_data="home:main")],
    ])

def plans_menu(game):
    kb = []
    for key, plan in sorted(PAYMENT_PLANS.items(), key=lambda x: x[1]["order"]):
        enabled = PLAN_ENABLED.get(key, True)
        label = (f"{plan['label']} — ₹{plan['amount']}" if enabled
                 else f"{plan['label']} — OFF")
        kb.append([InlineKeyboardButton(
            label,
            callback_data=(f"plan:{game}:{key}" if enabled else f"planoff:{key}")
        )])
    if any(PLAN_ENABLED.get(key, True) for key in PAYMENT_PLANS):
        kb.append([InlineKeyboardButton("🎟 Coupon Apply", callback_data=f"coupon:{game}")])
    kb.append([InlineKeyboardButton("🔙 Back", callback_data="back_main")])
    return InlineKeyboardMarkup(kb)

def admin_action_menu(payment_id):
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Approve", callback_data=f"approve:{payment_id}"),
        InlineKeyboardButton("❌ Reject",  callback_data=f"reject:{payment_id}"),
    ]])

def more_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❓ FAQ", callback_data="faq:main")],
        [InlineKeyboardButton("📞 Support", callback_data="support:start")],
        [InlineKeyboardButton("🎁 Refer & Earn", callback_data="referral:me")],
        [InlineKeyboardButton("ℹ️ About Bot", callback_data="about:me")],
    ])


# ---------------- SAFE EDIT HELPER ----------------
async def safe_edit_or_send(query, text, reply_markup=None, parse_mode="HTML"):
    try:
        await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except Exception as e:
        err = str(e).lower()
        if "no text" in err or "message can't be edited" in err or "message to edit" in err:
            try:
                await query.message.delete()
            except Exception:
                pass
            await query.message.chat.send_message(text, parse_mode=parse_mode, reply_markup=reply_markup)
        else:
            raise


# ---------------- WELCOME HELPER ----------------
async def send_welcome(target, first_name, member_flag, context):
    if member_flag:
        text = (
            f"<b>🎉 Welcome, {first_name}!</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"👑 <b>Shadow Cheats 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗦𝗘𝗥𝗩𝗜𝗖𝗘𝗦</b>\n\n"
            f"╭━━━━━━━━━━━━━━━━━━╮\n"
            f"│ 💎 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗤𝘂𝗮𝗹𝗶𝘁𝘆 𝗙𝗶𝗹𝗲𝘀\n"
            f"│ 🔥 𝗣𝗮𝗶𝗱 𝗟𝗼𝗮𝗱𝗲𝗿 & 𝗠𝗼𝗱\n"
            f"│ 🛡️ 𝗦𝗲𝗰𝘂𝗿𝗶𝘁𝘆 𝗙𝗼𝗰𝘂𝘀𝗲𝗱\n"
            f"│ 💰 𝗕𝗲𝘀𝘁 𝗣𝗿𝗶𝗰𝗲𝘀 + 𝗤𝘂𝗮𝗹𝗶𝘁𝘆\n"
            f"│ ⚡ 𝗣𝗿𝗲𝗺𝗶𝘂𝗺 𝗦𝗲𝗿𝘃𝗶𝗰𝗲\n"
            f"╰━━━━━━━━━━━━━━━━━━╯\n\n"
            f"🛒 <b>𝗦𝗲𝗹𝗲𝗰𝘁 𝗕𝘂𝘆 𝗞𝗲𝘆𝘀 𝗕𝗲𝗹𝗼𝘄 👇</b>"
        )
        kb = main_menu()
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
            await target.reply_photo(photo=WELCOME_PHOTO_FILE_ID, caption=text, parse_mode="HTML", reply_markup=kb)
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
            await context.bot.send_photo(chat_id=chat_id, photo=QR_CODE_FILE_ID, caption=text, parse_mode="HTML")
            return
        except Exception as e:
            logger.error(f"QR send failed: {e}")
    await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="HTML")


# ---------------- ERROR HANDLER ----------------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f"Exception while handling update: {context.error}", exc_info=context.error)


# ---------------- REMINDER JOB ----------------
async def reminder_job(context: ContextTypes.DEFAULT_TYPE):
    """Har 30 min mein check karo — expiring subscriptions."""
    now = datetime.now()
    for storage_id, sub in list(subscriptions.items()):
        uid = str(sub.get("user_id", storage_id.split("|", 1)[0]))
        game = sub.get("game", "VIP")
        try:
            expires = datetime.fromisoformat(sub["expires_at"])
            delta = (expires - now).total_seconds()
            # 30 min to 60 min remaining → notify
            if 1800 <= delta <= 3600 and not sub.get("reminded"):
                sub["reminded"] = True
                save_subscriptions()
                try:
                    await context.bot.send_message(
                        chat_id=int(uid),
                        text=(
                            f"⏰ <b>Subscription Expiry Reminder</b>\n"
                            f"━━━━━━━━━━━━━━━━━━\n\n"
                            f"🎮 Game: <b>{escape(str(game))}</b>\n"
                            f"📅 Plan: <b>{sub['plan_label']}</b>\n"
                            f"⏳ Expires in: <b>1 hour</b>\n\n"
                            f"🔄 Renew karna hai? Plans menu kholo:\n"
                            f"/start → game → 💎 Paid"
                        ),
                        parse_mode="HTML",
                    )
                except Exception as e:
                    logger.warning(f"Reminder to {uid} failed: {e}")
        except Exception:
            pass


# ---------------- /start ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if is_banned(user_id):
        await update.message.reply_text("🚫 Aapko ban kiya gaya hai.\nAdmin se contact karein.")
        return

    is_new_user = user_id not in all_users
    if is_new_user:
        all_users.add(user_id)
        save_users()

    get_or_create_referral(user_id)
    # Attribute only genuinely new bot users. Existing users cannot claim later.
    if is_new_user and context.args:
        ref_uid, _ = find_referrer_by_code(context.args[0])
        if ref_uid and ref_uid != str(user_id):
            referrals[str(user_id)]["referred_by"] = str(ref_uid)
            save_referrals()

    user_context.pop(user_id, None)
    first_name = escape(update.effective_user.first_name or "Dost")
    member = await is_member(user_id, context)
    if member:
        await credit_verified_referral(user_id, context)
    await send_welcome(update.message, first_name, member, context)


# ---------------- BUTTON HANDLER ----------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    # Rate limit check
    if not check_rate_limit(user_id):
        await query.answer("⚠️ Too fast! Wait a moment.", show_alert=True)
        return

    if is_banned(user_id):
        await query.answer("🚫 You are banned", show_alert=True)
        return

    # Admin approve/reject
    if data.startswith(("approve:", "reject:")):
        await handle_admin_action(query, context, user_id, data)
        return

    # Membership gate
    if data.startswith(("game:", "free:", "paid:", "plan:", "coupon:")):
        if not await is_member(user_id, context):
            await query.answer("⚠️ Pehle saare channels join karein! /start bhejein.", show_alert=True)
            return

    # VERIFY
    if data == "verify_join":
        if await is_member(user_id, context):
            await credit_verified_referral(user_id, context)
            await query.answer("✅ Verified!")
            first_name = query.from_user.first_name or "Dost"
            try:
                await query.message.delete()
            except Exception:
                pass
            await send_welcome(query.message, first_name, True, context)
        else:
            await query.answer("❌ Aapne saare channels join nahi kiye!\n\n1. Main Channel\n2. Shadow Free Chat\n3. Feedback Channel\n\nSab join karo, phir Verify dabao.", show_alert=True)
        return

    # Disabled plans are visible as OFF but cannot be selected.
    if data.startswith("planoff:"):
        await query.answer("❌ Yeh plan abhi OFF hai.", show_alert=True)
        return

    # MORE MENU
    if data == "more:menu":
        await query.answer()
        await safe_edit_or_send(
            query,
            "🎁 <b>More Options</b>\n\nChoose an option:",
            reply_markup=more_menu(),
        )
        return

    # FAQ
    if data == "faq:main":
        await query.answer()
        kb = [
            [InlineKeyboardButton("❓ How to use?", callback_data="faq:1")],
            [InlineKeyboardButton("💰 How to pay?", callback_data="faq:2")],
            [InlineKeyboardButton("🔑 How to get key?", callback_data="faq:3")],
            [InlineKeyboardButton("⏰ Subscription?", callback_data="faq:4")],
            [InlineKeyboardButton("🔙 Back", callback_data="more:menu")],
        ]
        await safe_edit_or_send(query, "📖 <b>FAQ</b>\n\nChoose a question:", reply_markup=InlineKeyboardMarkup(kb))
        return

    if data.startswith("faq:"):
        await query.answer()
        faq_id = data.split(":")[1]
        faqs = {
            "1": ("❓ How to use?", "1. /start bhejo\n2. 3 channels join karo\n3. Verify dabao\n4. Game select karo\n5. Free ya Paid choose karo\n6. File + Video + Key milega"),
            "2": ("💰 How to pay?", "1. Game select karo\n2. 💎 Paid Server choose karo\n3. Plan select karo\n4. QR scan karke pay karo\n5. Screenshot admin ko bhejo\n6. Admin approve karega → access mil jayega"),
            "3": ("🔑 How to get key?", "Payment approve hone pe key auto-generate hoti hai. /mykey command se apni keys dekh sakte ho. Key save kar lo!"),
            "4": ("⏰ Subscription?", "Har game ka VIP alag hai. Payment ke baad sirf selected game ka VIP access milega. Expiry pe reminder aayega."),
        }
        if faq_id in faqs:
            title, answer = faqs[faq_id]
            kb = [[InlineKeyboardButton("🔙 Back to FAQ", callback_data="faq:main")]]
            await safe_edit_or_send(query, f"<b>{title}</b>\n\n{answer}", reply_markup=InlineKeyboardMarkup(kb))
        return

    # SUPPORT
    if data == "support:start":
        await query.answer()
        user_context[user_id] = {"action": "support"}
        await safe_edit_or_send(
            query,
            "📞 <b>Support Ticket</b>\n\nApni problem likh ke bhejein. Admin reply karega.\n\nExample:\n<code>Mera payment approve nahi hua P0001</code>",
        )
        return

    # REFERRAL
    if data == "referral:me":
        await query.answer()
        ref = get_or_create_referral(user_id)
        bot_username = (await context.bot.get_me()).username
        link = f"https://t.me/{bot_username}?start={ref['code']}"
        await safe_edit_or_send(
            query,
            f"🎁 <b>Refer & Earn</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🔗 <b>Your Link:</b>\n<code>{link}</code>\n\n"
            f"🎟 <b>Your Code:</b> <code>{ref['code']}</code>\n"
            f"👥 <b>Successful referrals:</b> {len(ref['referred_users'])} users\n"
            f"💰 <b>Wallet Balance:</b> ₹{ref.get('wallet_balance', 0)}\n\n"
            f"💡 Har naye user ke teeno channels verify karne par ₹20 milenge. VIP purchase zaroori nahi hai.\n"
            f"Wallet balance VIP plan ke payment mein use kar sakte hain.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="more:menu")]]),
        )
        return

    # ABOUT
    if data == "about:me":
        await query.answer()
        await safe_edit_or_send(
            query,
            f"ℹ️ <b>About Bot</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🤖 <b>VIP CORE Bot</b>\n"
            f"📦 Premium Files (BGMI, PUBG, etc.)\n"
            f"🎬 Step-by-Step Tutorials\n"
            f"🔑 Auto Key Delivery\n"
            f"⚡ Fast Support\n\n"
            f"📞 <b>Contact:</b>\n"
            f"@{ADMIN_USERNAME or 'admin'}\n\n"
            f"⚙️ <b>Build By SecureX Rebrand Automation</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="more:menu")]]),
        )
        return

    # HOME button returns to the main game-selection screen.
    if data == "home:main":
        await query.answer()
        await safe_edit_or_send(query, "🏠 <b>Home</b>\n\n👇 Apna game select karein:", reply_markup=game_menu())
        return

    # MY KEY button shows the user's active game-wise VIP keys.
    if data == "mykey:show":
        await query.answer()
        active = get_all_active_subscriptions(user_id)
        if not active:
            text = "❌ Aapki koi active VIP key nahi hai. Har game ka VIP access alag hota hai."
        else:
            lines = ["🔐 <b>Your Active Game-wise VIP Keys</b>", "━━━━━━━━━━━━━━━━━━"]
            for sub in active:
                time_left = format_time_remaining(sub["expires_at"])
                game_name = escape(str(sub.get("game", "Unknown")))
                key_value = escape(str(sub.get("key") or "N/A"))
                lines.append(
                    f"\n🎮 <b>{game_name}</b>\n"
                    f"📅 Plan: <b>{escape(str(sub['plan_label']))}</b>\n"
                    f"⏳ Remaining: <b>{time_left}</b>\n"
                    f"🔑 Key: <code>{key_value}</code>"
                )
            text = "\n".join(lines)
        await safe_edit_or_send(query, text, reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back", callback_data="home:main")]
        ]))
        return

    # GAME SELECTED
    if data.startswith("game:"):
        await query.answer()
        game = data.split(":")[1]
        await safe_edit_or_send(
            query,
            f"🎮 Selected: <b>{game}</b>\n\nChoose server type:",
            reply_markup=server_menu(game),
        )
        return

    # FREE — deliver free video, file, and shared Free Server master key.
    if data.startswith("free:"):
        await query.answer("⏳ File bhej raha hai...")
        game = data.split(":", 1)[1]
        file_id = FREE_FILES.get(game)
        if not file_id or file_id.startswith("PLACEHOLDER"):
            await safe_edit_or_send(query, f"❌ <b>{escape(game)}</b> ki FREE file abhi available nahi hai.")
            return
        try:
            vid = PUBLIC_VIDEOS.get(game)
            if vid and not vid.startswith("PLACEHOLDER"):
                try:
                    await context.bot.send_video(
                        chat_id=user_id, video=vid,
                        caption=f"🎬 <b>{escape(game)}</b> — Tutorial",
                        parse_mode="HTML",
                    )
                except Exception as e:
                    logger.warning(f"free video delivery failed: {e}")

            await context.bot.send_document(
                chat_id=user_id, document=file_id,
                caption=get_pak_caption(game), parse_mode="HTML",
            )

            # The same key is delivered for every FREE game/server only.
            master_key = get_master_key()
            if master_key:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"🔑 <b>Free Server Key</b>\n"
                        f"━━━━━━━━━━━━━━━━━━\n\n"
                        f"🎮 Game: <b>{escape(game)}</b>\n"
                        f"📦 Type: <b>FREE</b>\n\n"
                        f"🔐 <b>Your Key:</b>\n"
                        f"<code>{escape(str(master_key))}</code>\n\n"
                        f"📌 Key save kar lo!"
                    ),
                    parse_mode="HTML",
                )
            elif ADMIN_USERNAME:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔑 <b>Free Server key abhi set nahi hai. Admin se contact karein:</b>",
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🔑 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")
                    ]]),
                )

            await safe_edit_or_send(
                query, f"✅ Free file sent for <b>{escape(game)}</b>.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 Back", callback_data="back_main")
                ]]),
            )
        except Exception as e:
            logger.error(f"free send failed: {e}")
            await safe_edit_or_send(query, f"❌ Error: <code>{escape(str(e)[:150])}</code>")
        return

    # PAID
    if data.startswith("paid:"):
        await query.answer()
        game = data.split(":")[1]
        if not PAID_FILES.get(game) or PAID_FILES.get(game).startswith("PLACEHOLDER"):
            await safe_edit_or_send(query, f"💎 <b>{game}</b> VIP abhi available nahi hai.")
            return

        sub = get_active_subscription(user_id, game)
        if sub:
            time_left = format_time_remaining(sub["expires_at"])
            await query.answer(f"✅ Access valid! {time_left} remaining", show_alert=False)
            try:
                vid = VIP_VIDEOS.get(game)
                if vid and not vid.startswith("PLACEHOLDER"):
                    try:
                        await context.bot.send_video(chat_id=user_id, video=vid, caption=f"🎬 <b>{game}</b> — Steps Video", parse_mode="HTML")
                    except Exception as e:
                        logger.warning(f"sub video fail: {e}")
                vip_prefix = f"<b>💎 VIP ACCESS — {sub['plan_label']}</b>\n⏳ Valid for: <b>{time_left}</b>\n━━━━━━━━━━━━━━━━━━\n\n"
                await context.bot.send_document(chat_id=user_id, document=PAID_FILES[game], caption=get_pak_caption(game, prefix=vip_prefix), parse_mode="HTML")
                sub_key = sub.get("key")
                if sub_key:
                    await context.bot.send_message(chat_id=user_id, text=f"🔑 <b>Your Key:</b> <code>{sub_key}</code>\n⏳ Valid for: <b>{time_left}</b>", parse_mode="HTML")
                await safe_edit_or_send(
                    query,
                    f"✅ <b>VIP File Sent</b>\n\n🎮 <b>{game}</b>\n📅 {sub['plan_label']}\n⏳ Remaining: <b>{time_left}</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_main")]]),
                )
            except Exception as e:
                logger.error(f"sub delivery error: {e}")
                await safe_edit_or_send(query, f"❌ Error: <code>{str(e)[:150]}</code>")
            return

        await safe_edit_or_send(
            query,
            f"💎 <b>Paid Server for {game}</b>\n\n📅 Apna plan select karein:",
            reply_markup=plans_menu(game),
        )
        return

    # COUPON APPLY
    if data.startswith("coupon:"):
        await query.answer()
        game = data.split(":")[1]
        user_context[user_id] = {"action": "coupon_apply", "game": game}
        await safe_edit_or_send(
            query,
            f"🎟 <b>Coupon Apply</b>\n\n"
            f"Game: <b>{game}</b>\n\n"
            f"Coupon code type karo:\n"
            f"Example: <code>SAVE20</code>",
        )
        return

    # SHOW PLANS (used after a coupon is validated)
    if data.startswith("plans:"):
        await query.answer()
        game = data.split(":", 1)[1]
        await safe_edit_or_send(
            query,
            f"💎 <b>Paid Server for {game}</b>\n\n📅 Apna plan select karein:",
            reply_markup=plans_menu(game),
        )
        return

    # PLAN SELECTED
    if data.startswith("plan:"):
        _, game, plan_key = data.split(":")
        plan = PAYMENT_PLANS.get(plan_key)
        if not plan:
# ---------------- BUTTON HANDLER ----------------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    data = query.data

    # Rate limit check
    if not check_rate_limit(user_id):
        await query.answer("⚠️ Too fast! Wait a moment.", show_alert=True)
        return

    if is_banned(user_id):
        await query.answer("🚫 You are banned", show_alert=True)
        return

    # Admin approve/reject
    if data.startswith(("approve:", "reject:")):
        await handle_admin_action(query, context, user_id, data)
        return

    # Membership gate
    if data.startswith(("buy:", "game:", "free:", "paid:", "plan:", "coupon:", "account:", "howtobuy:")):
        if not await is_member(user_id, context):
            await query.answer("⚠️ Pehle saare channels join karein! /start bhejein.", show_alert=True)
            return

    # VERIFY
    if data == "verify_join":
        if await is_member(user_id, context):
            await credit_verified_referral(user_id, context)
            await query.answer("✅ Verified!")
            first_name = query.from_user.first_name or "Dost"
            try:
                await query.message.delete()
            except Exception:
                pass
            await send_welcome(query.message, first_name, True, context)
        else:
            await query.answer("❌ Aapne saare channels join nahi kiye!\n\n1. Main Channel\n2. Shadow Free Chat\n3. Feedback Channel\n\nSab join karo, phir Verify dabao.", show_alert=True)
        return

    # Disabled plans
    if data.startswith("planoff:"):
        await query.answer("❌ Yeh plan abhi OFF hai.", show_alert=True)
        return

    # MORE MENU
    if data == "more:menu":
        await query.answer()
        await safe_edit_or_send(
            query,
            "🎁 <b>More Options</b>\n\nChoose an option:",
            reply_markup=more_menu(),
        )
        return

    # FAQ
    if data == "faq:main":
        await query.answer()
        kb = [
            [InlineKeyboardButton("❓ How to use?", callback_data="faq:1")],
            [InlineKeyboardButton("💰 How to pay?", callback_data="faq:2")],
            [InlineKeyboardButton("🔑 How to get key?", callback_data="faq:3")],
            [InlineKeyboardButton("⏰ Subscription?", callback_data="faq:4")],
            [InlineKeyboardButton("🔙 Back", callback_data="more:menu")],
        ]
        await safe_edit_or_send(query, "📖 <b>FAQ</b>\n\nChoose a question:", reply_markup=InlineKeyboardMarkup(kb))
        return

    if data.startswith("faq:"):
        await query.answer()
        faq_id = data.split(":")[1]
        faqs = {
            "1": ("❓ How to use?", "1. /start bhejo\n2. 3 channels join karo\n3. Verify dabao\n4. Game select karo\n5. Free ya Paid choose karo\n6. File + Video + Key milega"),
            "2": ("💰 How to pay?", "1. Game select karo\n2. 💎 Paid Server choose karo\n3. Plan select karo\n4. QR scan karke pay karo\n5. Screenshot admin ko bhejo\n6. Admin approve karega → access mil jayega"),
            "3": ("🔑 How to get key?", "Payment approve hone pe key auto-generate hoti hai. /mykey command se apni keys dekh sakte ho. Key save kar lo!"),
            "4": ("⏰ Subscription?", "Har game ka VIP alag hai. Payment ke baad sirf selected game ka VIP access milega. Expiry pe reminder aayega."),
        }
        if faq_id in faqs:
            title, answer = faqs[faq_id]
            kb = [[InlineKeyboardButton("🔙 Back to FAQ", callback_data="faq:main")]]
            await safe_edit_or_send(query, f"<b>{title}</b>\n\n{answer}", reply_markup=InlineKeyboardMarkup(kb))
        return

    # SUPPORT
    if data == "support:start":
        await query.answer()
        user_context[user_id] = {"action": "support"}
        await safe_edit_or_send(
            query,
            "📞 <b>Support Ticket</b>\n\nApni problem likh ke bhejein. Admin reply karega.\n\nExample:\n<code>Mera payment approve nahi hua P0001</code>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="home:main")]]),
        )
        return

    # REFERRAL
    if data == "referral:me":
        await query.answer()
        ref = get_or_create_referral(user_id)
        bot_username = (await context.bot.get_me()).username
        link = f"https://t.me/{bot_username}?start={ref['code']}"
        await safe_edit_or_send(
            query,
            f"🎁 <b>Refer & Earn</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🔗 <b>Your Link:</b>\n<code>{link}</code>\n\n"
            f"🎟 <b>Your Code:</b> <code>{ref['code']}</code>\n"
            f"👥 <b>Successful referrals:</b> {len(ref['referred_users'])} users\n"
            f"💰 <b>Wallet Balance:</b> ₹{ref.get('wallet_balance', 0)}\n\n"
            f"💡 Har naye user ke teeno channels verify karne par ₹20 milenge. VIP purchase zaroori nahi hai.\n"
            f"Wallet balance VIP plan ke payment mein use kar sakte hain.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="more:menu")]]),
        )
        return

    # ABOUT
    if data == "about:me":
        await query.answer()
        await safe_edit_or_send(
            query,
            f"ℹ️ <b>About Bot</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🤖 <b>Shadow Cheats Bot</b>\n"
            f"📦 Premium Files (BGMI, PUBG, etc.)\n"
            f"🎬 Step-by-Step Tutorials\n"
            f"🔑 Auto Key Delivery\n"
            f"⚡ Fast Support\n\n"
            f"📞 <b>Contact:</b>\n"
            f"@{ADMIN_USERNAME or 'admin'}\n\n"
            f"⚙️ <b>Build By SecureX Rebrand Automation</b>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="more:menu")]]),
        )
        return

    # BUY NOW -> game selection
    if data == "buy:menu":
        await query.answer()
        await safe_edit_or_send(
            query,
            "🛍️ <b>BUY NOW</b>\n\n👇 Apna game select karein:",
            reply_markup=game_menu(),
        )
        return

    # HOME button returns to 4-button main menu
    if data == "home:main":
        await query.answer()
        await safe_edit_or_send(
            query,
            "👑 <b>Shadow Cheats 𝗣𝗥𝗘𝗠𝗜𝗨𝗠 𝗦𝗘𝗥𝗩𝗜𝗖𝗘𝗦</b>\n\n🛒 <b>𝗦𝗲𝗹𝗲𝗰𝘁 𝗕𝘂𝘆 𝗞𝗲𝘆𝘀 𝗕𝗲𝗹𝗼𝘄 👇</b>",
            reply_markup=main_menu(),
        )
        return

    # MY ACCOUNT
    if data == "account:show":
        await query.answer()
        ref = get_or_create_referral(user_id)
        active = get_all_active_subscriptions(user_id)
        uname = query.from_user.username or "N/A"
        await safe_edit_or_send(
            query,
            f"👤 <b>MY ACCOUNT</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🆔 <b>User ID:</b> <code>{user_id}</code>\n"
            f"👤 <b>Username:</b> @{escape(uname)}\n"
            f"🎟 <b>Referral Code:</b> <code>{ref['code']}</code>\n"
            f"💰 <b>Wallet Balance:</b> ₹{ref.get('wallet_balance', 0)}\n"
            f"👥 <b>Referrals:</b> {len(ref.get('referred_users', []))} users\n"
            f"💎 <b>Active VIPs:</b> {len(active)}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎁 Refer & Earn", callback_data="referral:me")],
                [InlineKeyboardButton("🔙 Back", callback_data="home:main")],
            ]),
        )
        return

    # HOW TO BUY
    if data == "howtobuy:show":
        await query.answer()
        await safe_edit_or_send(
            query,
            "📖 <b>HOW TO BUY</b>\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "1️⃣ <b>🛍️ BUY NOW</b> dabao\n"
            "2️⃣ Apna game select karo (BGMI / AIR / PUBG / KR)\n"
            "3️⃣ <b>🔵 Paid Server (VIP)</b> choose karo\n"
            "4️⃣ Plan select karo\n"
            "5️⃣ QR scan karke payment karo\n"
            "6️⃣ Payment screenshot bhejo\n"
            "7️⃣ Admin approve karega → File + Video + Key mil jayegi ✅",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🛍️ BUY NOW", callback_data="buy:menu")],
                [InlineKeyboardButton("🔙 Back", callback_data="home:main")],
            ]),
        )
        return

    # MY KEY button
    if data == "mykey:show":
        await query.answer()
        active = get_all_active_subscriptions(user_id)
        if not active:
            text = "❌ Aapki koi active VIP key nahi hai. Har game ka VIP access alag hota hai."
        else:
            lines = ["🔐 <b>Your Active Game-wise VIP Keys</b>", "━━━━━━━━━━━━━━━━━━"]
            for sub in active:
                time_left = format_time_remaining(sub["expires_at"])
                game_name = escape(str(sub.get("game", "Unknown")))
                key_value = escape(str(sub.get("key") or "N/A"))
                lines.append(
                    f"\n🎮 <b>{game_name}</b>\n"
                    f"📅 Plan: <b>{escape(str(sub['plan_label']))}</b>\n"
                    f"⏳ Remaining: <b>{time_left}</b>\n"
                    f"🔑 Key: <code>{key_value}</code>"
                )
            text = "\n".join(lines)
        await safe_edit_or_send(query, text, reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 Back", callback_data="home:main")]
        ]))
        return

    # GAME SELECTED
    if data.startswith("game:"):
        await query.answer()
        game = data.split(":")[1]
        await safe_edit_or_send(
            query,
            f"🎮 Selected: <b>{game}</b>\n\nChoose server type:",
            reply_markup=server_menu(game),
        )
        return

    # FREE
    if data.startswith("free:"):
        await query.answer("⏳ File bhej raha hai...")
        game = data.split(":", 1)[1]
        file_id = FREE_FILES.get(game)
        if not file_id or file_id.startswith("PLACEHOLDER"):
            await safe_edit_or_send(query, f"❌ <b>{escape(game)}</b> ki FREE file abhi available nahi hai.")
            return
        try:
            vid = PUBLIC_VIDEOS.get(game)
            if vid and not vid.startswith("PLACEHOLDER"):
                try:
                    await context.bot.send_video(
                        chat_id=user_id, video=vid,
                        caption=f"🎬 <b>{escape(game)}</b> — Tutorial",
                        parse_mode="HTML",
                    )
                except Exception as e:
                    logger.warning(f"free video delivery failed: {e}")

            await context.bot.send_document(
                chat_id=user_id, document=file_id,
                caption=get_pak_caption(game), parse_mode="HTML",
            )

            master_key = get_master_key()
            if master_key:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=(
                        f"🔑 <b>Free Server Key</b>\n"
                        f"━━━━━━━━━━━━━━━━━━\n\n"
                        f"🎮 Game: <b>{escape(game)}</b>\n"
                        f"📦 Type: <b>FREE</b>\n\n"
                        f"🔐 <b>Your Key:</b>\n"
                        f"<code>{escape(str(master_key))}</code>\n\n"
                        f"📌 Key save kar lo!"
                    ),
                    parse_mode="HTML",
                )
            elif ADMIN_USERNAME:
                await context.bot.send_message(
                    chat_id=user_id,
                    text="🔑 <b>Free Server key abhi set nahi hai. Admin se contact karein:</b>",
                    parse_mode="HTML",
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🔑 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")
                    ]]),
                )

            await safe_edit_or_send(
                query, f"✅ Free file sent for <b>{escape(game)}</b>.",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 Back", callback_data="back_main")
                ]]),
            )
        except Exception as e:
            logger.error(f"free send failed: {e}")
            await safe_edit_or_send(query, f"❌ Error: <code>{escape(str(e)[:150])}</code>")
        return

    # PAID
    if data.startswith("paid:"):
        await query.answer()
        game = data.split(":")[1]
        if not PAID_FILES.get(game) or PAID_FILES.get(game).startswith("PLACEHOLDER"):
            await safe_edit_or_send(query, f"💎 <b>{game}</b> VIP abhi available nahi hai.")
            return

        sub = get_active_subscription(user_id, game)
        if sub:
            time_left = format_time_remaining(sub["expires_at"])
            await query.answer(f"✅ Access valid! {time_left} remaining", show_alert=False)
            try:
                vid = VIP_VIDEOS.get(game)
                if vid and not vid.startswith("PLACEHOLDER"):
                    try:
                        await context.bot.send_video(chat_id=user_id, video=vid, caption=f"🎬 <b>{game}</b> — Steps Video", parse_mode="HTML")
                    except Exception as e:
                        logger.warning(f"sub video fail: {e}")
                vip_prefix = f"<b>💎 VIP ACCESS — {sub['plan_label']}</b>\n⏳ Valid for: <b>{time_left}</b>\n━━━━━━━━━━━━━━━━━━\n\n"
                await context.bot.send_document(chat_id=user_id, document=PAID_FILES[game], caption=get_pak_caption(game, prefix=vip_prefix), parse_mode="HTML")
                sub_key = sub.get("key")
                if sub_key:
                    await context.bot.send_message(chat_id=user_id, text=f"🔑 <b>Your Key:</b> <code>{sub_key}</code>\n⏳ Valid for: <b>{time_left}</b>", parse_mode="HTML")
                await safe_edit_or_send(
                    query,
                    f"✅ <b>VIP File Sent</b>\n\n🎮 <b>{game}</b>\n📅 {sub['plan_label']}\n⏳ Remaining: <b>{time_left}</b>",
                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="back_main")]]),
                )
            except Exception as e:
                logger.error(f"sub delivery error: {e}")
                await safe_edit_or_send(query, f"❌ Error: <code>{str(e)[:150]}</code>")
            return

        await safe_edit_or_send(
            query,
            f"💎 <b>Paid Server for {game}</b>\n\n📅 Apna plan select karein:",
            reply_markup=plans_menu(game),
        )
        return

    # COUPON APPLY
    if data.startswith("coupon:"):
        await query.answer()
        game = data.split(":")[1]
        user_context[user_id] = {"action": "coupon_apply", "game": game}
        await safe_edit_or_send(
            query,
            f"🎟 <b>Coupon Apply</b>\n\n"
            f"Game: <b>{game}</b>\n\n"
            f"Coupon code type karo:\n"
            f"Example: <code>SAVE20</code>",
        )
        return

    # SHOW PLANS
    if data.startswith("plans:"):
        await query.answer()
        game = data.split(":", 1)[1]
        await safe_edit_or_send(
            query,
            f"💎 <b>Paid Server for {game}</b>\n\n📅 Apna plan select karein:",
            reply_markup=plans_menu(game),
        )
        return

    # PLAN SELECTED
    if data.startswith("plan:"):
        _, game, plan_key = data.split(":")
        plan = PAYMENT_PLANS.get(plan_key)
        if not plan:
            await query.answer("Invalid plan", show_alert=True)
            return
        if not PLAN_ENABLED.get(plan_key, True):
            await query.answer("❌ Yeh plan abhi OFF hai.", show_alert=True)
            return
        pending = user_context.get(user_id, {})
        coupon_code = pending.get("coupon") if pending.get("action") == "coupon_applied" and pending.get("game") == game else None
        coupon_data = coupons.get(coupon_code, {}) if coupon_code else {}
        coupon_discount = (
            int(coupon_data.get("discount", 0))
            if coupon_data and int(coupon_data.get("uses_left", 0)) > 0
            else 0
        )
        if not coupon_discount:
            coupon_code = None
        ref = get_or_create_referral(user_id)
        price = int(plan["amount"])
        after_coupon = max(0, price - (int(price * coupon_discount / 100) if coupon_discount else 0))
        wallet_used = min(int(ref.get("wallet_balance", 0)), after_coupon)
        final_price = after_coupon - wallet_used
        user_context[user_id] = {
            "game": game, "plan_key": plan_key, "coupon_code": coupon_code,
            "coupon_discount": coupon_discount, "wallet_used": wallet_used,
            "final_amount": final_price,
        }
        await query.answer()
        await safe_edit_or_send(
            query,
            f"💳 <b>{plan['label']}</b> — ₹{final_price}\n"
            f"🎮 Game: <b>{game}</b>\n"
            f"🎁 Wallet used: <b>₹{wallet_used}</b>\n"
            f"🎟 Coupon discount: <b>{coupon_discount}%</b>\n\n"
            + ("✅ Wallet covers the full amount. Order admin approval ke liye submit hoga." if final_price == 0 else "👇 Remaining payment karein, phir screenshot bhejein:"),
        )
        if final_price == 0:
            payment_id = generate_payment_id()
            payments[payment_id] = {
                "user_id": user_id, "username": query.from_user.username or query.from_user.first_name or str(user_id),
                "game": game, "plan_key": plan_key, "plan_label": plan["label"],
                "amount": 0, "original_amount": price, "wallet_used": wallet_used,
                "coupon_code": coupon_code, "status": "pending", "key": None,
                "key_sent": False, "created_at": datetime.now().isoformat(),
            }
            ref["wallet_balance"] = int(ref.get("wallet_balance", 0)) - wallet_used
            save_referrals(); save_payments(); user_context.pop(user_id, None)
            if ADMIN_ID:
                await context.bot.send_message(chat_id=ADMIN_ID,
                    text=f"🎁 <b>Wallet-only VIP order</b>\nID: <code>{payment_id}</code>\nUser: <code>{user_id}</code>\nGame: {game}\nPlan: {plan['label']}\nWallet used: ₹{wallet_used}",
                    parse_mode="HTML", reply_markup=admin_action_menu(payment_id))
            await context.bot.send_message(chat_id=user_id, text=f"✅ Order <code>{payment_id}</code> submitted. Admin approval ke baad VIP access milega.", parse_mode="HTML")
        else:
            await show_qr(user_id, context)
        return

    # BACK
    if data == "back_main":
        await query.answer()
        await safe_edit_or_send(query, "🛍️ <b>Select a game:</b>", reply_markup=game_menu())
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
        create_subscription(buyer_id, game, payment["plan_key"], plan["label"], key_value=auto_key)
        log_admin(user_id, "APPROVE", f"{payment_id} → {buyer_id}")

        await query.answer("✅ Approved!")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass

        time_left = format_time_remaining(subscriptions[subscription_id(buyer_id, game)]["expires_at"])

        await query.message.reply_text(
            f"✅ Payment <code>{payment_id}</code> approved\n"
            f"🔑 Key: <code>{auto_key}</code>\n"
            f"⏳ Subscription: <b>{plan['label']}</b> ({time_left})\n"
            f"📤 Delivering...",
            parse_mode="HTML",
        )

        delivered = []

        vid = VIP_VIDEOS.get(game)
        if vid and not vid.startswith("PLACEHOLDER"):
            try:
                await context.bot.send_video(chat_id=buyer_id, video=vid, caption=f"🎬 <b>{game}</b> — Steps Video", parse_mode="HTML")
                delivered.append("video")
            except Exception as e:
                logger.error(f"video delivery: {e}")

        file_id = PAID_FILES.get(game)
        if file_id and not file_id.startswith("PLACEHOLDER"):
            try:
                vip_prefix = f"<b>💎 VIP CORE — {plan['label']}</b>\n🆔 <code>{payment_id}</code>\n⏳ Valid for: <b>{time_left}</b>\n━━━━━━━━━━━━━━━━━━\n\n"
                await context.bot.send_document(chat_id=buyer_id, document=file_id, caption=get_pak_caption(game, prefix=vip_prefix), parse_mode="HTML")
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
                    f"🔐 <b>Your Key:</b>\n<code>{auto_key}</code>\n\n"
                    f"✨ Sirf <b>{game}</b> ka VIP access active hai. Dusre games ke liye alag VIP chahiye.\n"
                    f"📌 Key save kar lo!",
                ),
                parse_mode="HTML",
            )
            delivered.append("key")
        except Exception as e:
            logger.error(f"key delivery: {e}")

        await query.message.reply_text(f"✅ Delivered: {', '.join(delivered) if delivered else '❌ nothing'}")

    else:
        payment["status"] = "rejected"
        wallet_used = int(payment.get("wallet_used", 0))
        if wallet_used and not payment.get("wallet_refunded"):
            buyer_ref = get_or_create_referral(buyer_id)
            buyer_ref["wallet_balance"] = int(buyer_ref.get("wallet_balance", 0)) + wallet_used
            payment["wallet_refunded"] = True
            save_referrals()
        save_payments()
        log_admin(user_id, "REJECT", payment_id)

        await query.answer("❌ Rejected")
        try:
            await query.edit_message_reply_markup(reply_markup=None)
        except Exception:
            pass
        await query.message.reply_text(f"❌ Payment <code>{payment_id}</code> rejected", parse_mode="HTML")

        try:
            await context.bot.send_message(
                chat_id=buyer_id,
                text=f"❌ <b>Payment Rejected</b>\n\n🆔 <code>{payment_id}</code>\nScreenshot verify nahi hui. Admin se contact karein.",
                parse_mode="HTML",
            )
        except Exception as e:
            logger.error(f"reject notify: {e}")


# ---------------- SCREENSHOT HANDLER ----------------
async def handle_screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = update.effective_user

    # Coupon apply text?
    if user_id in user_context and user_context[user_id].get("action") == "coupon_apply":
        return  # Text handler will handle

    if user_id not in user_context:
        return

    ctx = user_context.pop(user_id)
    if "game" not in ctx or "plan_key" not in ctx:
        return

    game     = ctx["game"]
    plan_key = ctx["plan_key"]
    plan     = PAYMENT_PLANS.get(plan_key)
    if not plan:
        return
    if not PLAN_ENABLED.get(plan_key, True):
        await update.message.reply_text("❌ Yeh plan ab OFF kar diya gaya hai. Naya plan select karein.")
        return

    # Apply discounts shown when the plan was selected.
    ref = get_or_create_referral(user_id)
    wallet_used = min(int(ctx.get("wallet_used", 0)), int(ref.get("wallet_balance", 0)))
    coupon_code = ctx.get("coupon_code")
    coupon_discount = int(ctx.get("coupon_discount", 0))
    final_amount = max(0, int(ctx.get("final_amount", plan["amount"])))
    if wallet_used:
        ref["wallet_balance"] = int(ref.get("wallet_balance", 0)) - wallet_used
        save_referrals()
    if coupon_code and coupon_discount > 0:
        coupon = coupons.get(coupon_code)
        if coupon and int(coupon.get("uses_left", 0)) > 0:
            coupon["uses_left"] = max(0, int(coupon["uses_left"]) - 1)
            save_coupons()
        else:
            coupon_code = None
            coupon_discount = 0

    payment_id = generate_payment_id()
    payments[payment_id] = {
        "user_id": user_id,
        "username": user.username or user.first_name or str(user_id),
        "game": game,
        "plan_key": plan_key,
        "plan_label": plan["label"],
        "amount": final_amount,
        "original_amount": plan["amount"],
        "discount_applied": coupon_discount,
        "wallet_used": wallet_used,
        "coupon_code": coupon_code,
        "coupon_discount": coupon_discount,
        "status": "pending",
        "key": None,
        "key_sent": False,
        "created_at": datetime.now().isoformat(),
    }
    save_payments()

    if ADMIN_ID:
        try:
            await context.bot.forward_message(chat_id=ADMIN_ID, from_chat_id=user_id, message_id=update.message.message_id)
        except Exception as e:
            logger.error(f"forward screenshot: {e}")
        total_discount = wallet_used > 0 or coupon_discount > 0
        was_text = f" (was ₹{plan['amount']})" if total_discount else ""
        discount_text = f"🎁 Wallet used: ₹{wallet_used} | Coupon: {coupon_discount}%\n" if total_discount else ""
        try:
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=(
                    f"💳 <b>New Payment Request</b>\n\n"
                    f"🆔 <code>{payment_id}</code>\n"
                    f"👤 @{user.username or 'N/A'} (<code>{user_id}</code>)\n"
                    f"🎮 {game}\n"
                    f"📅 {plan['label']}\n"
                    f"💰 ₹{final_amount}{was_text}\n"
                    f"{discount_text}\n"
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
        f"💰 ₹{final_amount}\n\n"
        f"⏳ Admin verify karega. Approve hone pe file + video + key milega.\n"
        f"✨ Payment se sirf selected game ka VIP access milega.",
        parse_mode="HTML",
    )


# ---------------- TEXT HANDLER (Coupon + Support) ----------------
async def handle_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_context:
        return
    action = user_context[user_id].get("action")

    # COUPON APPLY
    if action == "coupon_apply":
        code = update.message.text.strip().upper()
        game = user_context[user_id].get("game")
        coupon = coupons.get(code)

        if not coupon:
            await update.message.reply_text("❌ Invalid coupon code. Try again ya /start bhejo.")
            return
        if coupon["uses_left"] <= 0:
            await update.message.reply_text("❌ Coupon expired (no uses left).")
            return

        # Apply discount
        discount = coupon["discount"]
        user_context[user_id] = {"action": "coupon_applied", "game": game, "coupon": code}
        await update.message.reply_text(
            f"✅ <b>Coupon Applied!</b>\\n\\n"
            f"🎟 Code: <code>{code}</code>\\n"
            f"💰 Discount: <b>{discount}%</b>\\n\\n"
            f"Ab neeche button dabakar plan select karein.",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("💎 Choose Plan", callback_data=f"plans:{game}")
            ]]),
        )
        return

    # SUPPORT TICKET
    if action == "support":
        msg = update.message.text.strip()
        if len(msg) < 10:
            await update.message.reply_text("❌ Message too short (min 10 chars).")
            return
        ticket_id = generate_ticket_id()
        tickets[ticket_id] = {
            "user_id": user_id,
            "username": update.effective_user.username or str(user_id),
            "message": msg,
            "status": "open",
            "created_at": datetime.now().isoformat(),
        }
        save_tickets()
        user_context.pop(user_id, None)

        await update.message.reply_text(
            f"✅ <b>Ticket Created!</b>\n\n"
            f"🆔 <code>{ticket_id}</code>\n"
            f"⏳ Admin jaldi reply karega.",
            parse_mode="HTML",
        )

        if ADMIN_ID:
            try:
                await context.bot.send_message(
                    chat_id=ADMIN_ID,
                    text=(
                        f"📞 <b>New Support Ticket</b>\n\n"
                        f"🆔 <code>{ticket_id}</code>\n"
                        f"👤 @{update.effective_user.username or 'N/A'} (<code>{user_id}</code>)\n\n"
                        f"💬 <b>Message:</b>\n{msg}\n\n"
                        f"Reply: <code>/reply {ticket_id} &lt;message&gt;</code>"
                    ),
                    parse_mode="HTML",
                )
            except Exception as e:
                logger.error(f"ticket notify: {e}")
        return


# ---------------- ADMIN COMMANDS ----------------
async def cmd_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split(None, 2)
    if len(parts) < 3:
        await update.message.reply_text("Usage: <code>/key P0001 ABCD-1234</code>", parse_mode="HTML")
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
            text=f"🔑 <b>Your Key</b>\n\n🆔 <code>{payment_id}</code>\n🎮 {payment['game']}\n📅 {payment['plan_label']}\n\n🔐 <code>{key_value}</code>",
            parse_mode="HTML",
        )
        payment["key"] = key_value
        payment["key_sent"] = True
        save_payments()
        log_admin(user_id, "KEY", f"{payment_id}")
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
        text += f"<code>{pid}</code> — @{p['username']}\n  {p['game']} / {p['plan_label']} / ₹{p['amount']}\n\n"
    await update.message.reply_text(text, parse_mode="HTML")


async def cmd_mykey(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    active = get_all_active_subscriptions(user_id)
    if not active:
        await update.message.reply_text(
            "❌ Aapki koi active VIP key nahi hai. Har game ka VIP access alag hota hai."
        )
        return
    lines = ["🔐 <b>Your Active Game-wise VIP Keys</b>", "━━━━━━━━━━━━━━━━━━"]
    for sub in active:
        time_left = format_time_remaining(sub["expires_at"])
        game = escape(str(sub.get("game", "Unknown")))
        key_value = escape(str(sub.get("key") or "N/A"))
        lines.append(
            f"\n🎮 <b>{game}</b>\n"
            f"📅 Plan: <b>{escape(str(sub['plan_label']))}</b>\n"
            f"⏳ Remaining: <b>{time_left}</b>\n"
            f"🔑 Key: <code>{key_value}</code>"
        )
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")


# ---------------- /alert ----------------
async def cmd_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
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
            f"📢 <b>Alert Mail Bhejo</b>\n\nUsage:\n<code>/alert &lt;message&gt;</code>\n\n"
            f"🎤 <b>Voice:</b> {voice_status}\n🎲 <b>Chance:</b> {chance}%\n\n"
            f"• Voice set: <code>/savealertvoice</code>\n• Remove: <code>/removealertvoice</code>\n"
            f"• Chance: <code>/voicechance &lt;0-100&gt;</code>",
            parse_mode="HTML"
        )
        return
    alert_msg = escape(parts[1].strip())
    if not all_users:
        await update.message.reply_text("❌ Koi user registered nahi hai.")
        return
    voice_id = get_alert_voice_id()
    chance = alert_voice.get("chance", 50)
    if voice_id and should_send_voice():
        has_voice = True
        delivery_mode = f"🎤 Voice + 📝 Text ({chance}% chance)"
    else:
        has_voice = False
        delivery_mode = f"📝 Text only" + (f" (voice rolled out — {chance}% chance)" if voice_id else "")
    confirm = await update.message.reply_text(
        f"📤 <b>Sending alert to {len(all_users)} users...</b>\nMode: {delivery_mode}\n\n⏳ Please wait...",
        parse_mode="HTML"
    )
    timestamp = datetime.now().strftime("%d %b %Y, %I:%M %p")
    full_text = (
        f"🚨 <b>ALERT MAIL</b> 🚨\n━━━━━━━━━━━━━━━━━━\n\n{alert_msg}\n\n"
        f"━━━━━━━━━━━━━━━━━━\n📢 <b>VIP CORE Official</b>\n🕐 {timestamp}"
    )
    voice_short = f"🚨 ALERT MAIL — 🕐 {timestamp}"
    success = 0
    failed = 0
    blocked = []
    for uid in list(all_users):
        try:
            if has_voice and len(full_text) <= 1024:
                await context.bot.send_voice(chat_id=uid, voice=voice_id, caption=full_text, parse_mode="HTML")
            elif has_voice:
                try:
                    await context.bot.send_voice(chat_id=uid, voice=voice_id, caption=voice_short)
                except Exception as ve:
                    logger.warning(f"Voice failed: {ve}")
                await context.bot.send_message(chat_id=uid, text=full_text, parse_mode="HTML")
            else:
                await context.bot.send_message(chat_id=uid, text=full_text, parse_mode="HTML")
            success += 1
        except Exception as e:
            err = str(e).lower()
            if "blocked" in err or "chat not found" in err or "user is deactivated" in err:
                blocked.append(uid)
                all_users.discard(uid)
            failed += 1
        delay = 2 if has_voice else 1
        if success % 30 == 0 and success > 0:
            await asyncio.sleep(delay)
    if blocked:
        save_users()
    await confirm.edit_text(
        f"✅ <b>Alert Mail Sent!</b>\n\n📤 Success: <b>{success}</b>\n❌ Failed: <b>{failed}</b>\n"
        f"🚫 Blocked: <b>{len(blocked)}</b>\n👥 Total: <b>{len(all_users)}</b>\n"
        f"🎤 Voice: {'✅ Yes' if has_voice else '❌ No'}\n\n📝 <b>Message:</b>\n<i>{alert_msg[:200]}</i>",
        parse_mode="HTML"
    )


async def cmd_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    active_subs = 0
    for sub in subscriptions.values():
        try:
            if datetime.fromisoformat(sub["expires_at"]) > datetime.now():
                active_subs += 1
        except (KeyError, TypeError, ValueError):
            continue
    await update.message.reply_text(
        f"👥 <b>Registered Users:</b> <code>{len(all_users)}</code>\n"
        f"🎁 <b>Active Subscriptions:</b> <code>{active_subs}</code>\n"
        f"🚫 <b>Banned Users:</b> <code>{len(banned_users)}</code>\n"
        f"🎟 <b>Active Coupons:</b> <code>{len(coupons)}</code>",
        parse_mode="HTML"
    )


# ---------------- COUPON COMMANDS ----------------
async def cmd_coupon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split()
    if len(parts) < 2:
        await update.message.reply_text(
            "🎟 <b>Coupon Management</b>\n\n"
            "<code>/coupon add &lt;CODE&gt; &lt;DISCOUNT%&gt; &lt;USES&gt;</code>\n"
            "<code>/coupon list</code>\n"
            "<code>/coupon delete &lt;CODE&gt;</code>\n\n"
            "Example: <code>/coupon add SAVE20 20 100</code>",
            parse_mode="HTML"
        )
        return
    action = parts[1].lower()
    if action == "add" and len(parts) >= 5:
        try:
            code = parts[2].upper()
            discount = int(parts[3])
            uses = int(parts[4])
        except ValueError:
            await update.message.reply_text("❌ Invalid format")
            return
        if not 1 <= discount <= 90:
            await update.message.reply_text("❌ Discount 1-90%")
            return
        coupons[code] = {"discount": discount, "uses_left": uses, "created_by": user_id, "created_at": datetime.now().isoformat()}
        save_coupons()
        log_admin(user_id, "COUPON_ADD", f"{code} {discount}% x{uses}")
        await update.message.reply_text(
            f"✅ <b>Coupon Created!</b>\n\n🎟 Code: <code>{code}</code>\n💰 Discount: <b>{discount}%</b>\n📊 Uses: <b>{uses}</b>",
            parse_mode="HTML"
        )
    elif action == "list":
        if not coupons:
            await update.message.reply_text("No coupons")
            return
        text = "🎟 <b>Active Coupons:</b>\n\n"
        for code, c in coupons.items():
            text += f"<code>{code}</code> — {c['discount']}% off — uses: {c['uses_left']}\n"
        await update.message.reply_text(text, parse_mode="HTML")
    elif action == "delete" and len(parts) >= 3:
        code = parts[2].upper()
        if code in coupons:
            del coupons[code]
            save_coupons()
            log_admin(user_id, "COUPON_DEL", code)
            await update.message.reply_text(f"✅ Deleted {code}")
        else:
            await update.message.reply_text(f"❌ {code} not found")
    else:
        await update.message.reply_text("❌ Invalid action")


# ---------------- /reply (Support ticket reply) ----------------
async def cmd_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split(None, 2)
    if len(parts) < 3:
        await update.message.reply_text("Usage: <code>/reply T0001 &lt;message&gt;</code>", parse_mode="HTML")
        return
    ticket_id = parts[1].strip().upper()
    reply_msg = parts[2].strip()
    ticket = tickets.get(ticket_id)
    if not ticket:
        await update.message.reply_text(f"❌ {ticket_id} not found")
        return
    if ticket["status"] == "closed":
        await update.message.reply_text("⚠️ Ticket closed")
        return
    try:
        await context.bot.send_message(
            chat_id=ticket["user_id"],
            text=f"📞 <b>Support Reply</b>\n\n🆔 <code>{ticket_id}</code>\n\n{reply_msg}",
            parse_mode="HTML",
        )
        ticket["status"] = "closed"
        ticket["replied_at"] = datetime.now().isoformat()
        save_tickets()
        log_admin(user_id, "REPLY", ticket_id)
        await update.message.reply_text(f"✅ Reply sent for {ticket_id}")
    except Exception as e:
        await update.message.reply_text(f"❌ {e}")


async def cmd_tickets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    open_tickets = [(tid, t) for tid, t in tickets.items() if t["status"] == "open"]
    if not open_tickets:
        await update.message.reply_text("✅ No open tickets")
        return
    text = "📞 <b>Open Tickets:</b>\n\n"
    for tid, t in open_tickets:
        text += f"<code>{tid}</code> — @{t['username']}\n  {t['message'][:80]}\n\n"
    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /ban /unban /bans ----------------
async def cmd_ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split(None, 2)
    if len(parts) < 2:
        await update.message.reply_text("Usage: <code>/ban &lt;user_id&gt; [reason]</code>", parse_mode="HTML")
        return
    try:
        target = int(parts[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid ID")
        return
    reason = parts[2] if len(parts) >= 3 else "No reason"
    banned_users[str(target)] = {"reason": reason, "banned_at": datetime.now().isoformat()}
    save_bans()
    log_admin(user_id, "BAN", f"{target}: {reason}")
    await update.message.reply_text(f"🚫 User <code>{target}</code> banned.\nReason: {reason}", parse_mode="HTML")
    try:
        await context.bot.send_message(chat_id=target, text=f"🚫 You have been banned.\nReason: {reason}\nContact admin.")
    except Exception:
        pass


async def cmd_unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split()
    if len(parts) < 2:
        await update.message.reply_text("Usage: <code>/unban &lt;user_id&gt;</code>", parse_mode="HTML")
        return
    try:
        target = int(parts[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid ID")
        return
    if str(target) in banned_users:
        del banned_users[str(target)]
        save_bans()
        log_admin(user_id, "UNBAN", str(target))
        await update.message.reply_text(f"✅ User <code>{target}</code> unbanned", parse_mode="HTML")
    else:
        await update.message.reply_text(f"❌ {target} not banned")


async def cmd_bans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    if not banned_users:
        await update.message.reply_text("✅ No banned users")
        return
    text = "🚫 <b>Banned Users:</b>\n\n"
    for uid, b in banned_users.items():
        text += f"<code>{uid}</code> — {b['reason']}\n"
    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /activity (Admin activity log) ----------------
async def cmd_activity(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    if not activity_log:
        await update.message.reply_text("No activity")
        return
    text = "📋 <b>Admin Activity (last 20):</b>\n\n"
    for entry in activity_log[-20:]:
        text += f"🕐 {entry['time'][11:19]} — {entry['action']}\n  {entry['details']}\n\n"
    await update.message.reply_text(text, parse_mode="HTML")


# ---------------- /referral ----------------
async def cmd_referral(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ref = get_or_create_referral(user_id)
    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start={ref['code']}"
    await update.message.reply_text(
        f"🎁 <b>Refer & Earn</b>\n━━━━━━━━━━━━━━━━━━\n\n"
        f"🔗 <b>Your Link:</b>\n<code>{link}</code>\n\n"
        f"🎟 <b>Your Code:</b> <code>{ref['code']}</code>\n"
        f"👥 <b>Successful referrals:</b> {len(ref['referred_users'])} users\n"
        f"💰 <b>Wallet Balance:</b> ₹{ref.get('wallet_balance', 0)}\n\n"
        f"💡 Har naye user ke teeno channels verify karne par ₹20 milenge. VIP purchase zaroori nahi hai.\n"
        f"Wallet balance VIP plan ke payment mein use kar sakte hain.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back to Main", callback_data="back_main")]])
    )


# ---------------- /about ----------------
async def cmd_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"ℹ️ <b>About Bot</b>\n━━━━━━━━━━━━━━━━━━\n\n"
        f"🤖 <b>VIP CORE Bot</b>\n"
        f"📦 Premium Files (BGMI, PUBG, etc.)\n"
        f"🎬 Step-by-Step Tutorials\n"
        f"🔑 Auto Key Delivery\n"
        f"⚡ Fast Support\n\n"
        f"📞 <b>Contact:</b> @{ADMIN_USERNAME or 'admin'}\n\n"
        f"⚙️ <b>Build By SecureX Rebrand Automation</b>",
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
        await msg.reply_text("❌ Voice note bhejo caption <code>/savealertvoice</code> ke saath", parse_mode="HTML")
        return
    alert_voice["file_id"] = voice_obj.file_id
    save_alert_voice()
    log_admin(user_id, "VOICE_SAVE", "Alert voice saved")
    await msg.reply_text(
        f"✅ <b>Alert Voice Saved!</b>\n\n📊 Duration: {getattr(voice_obj, 'duration', 0)}s\n\n"
        f"✨ Ab /alert pe voice + text jayega!",
        parse_mode="HTML"
    )


async def cmd_remove_alert_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    alert_voice["file_id"] = None
    save_alert_voice()
    await update.message.reply_text("✅ Alert voice removed!")


async def cmd_voice_chance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    parts = update.message.text.split()
    current = alert_voice.get("chance", 50)
    if len(parts) < 2:
        await update.message.reply_text(
            f"🎲 <b>Alert Voice Chance</b>\n\nCurrent: <b>{current}%</b>\n\n"
            f"<code>/voicechance &lt;0-100&gt;</code>",
            parse_mode="HTML"
        )
        return
    try:
        new_chance = int(parts[1])
        if not 0 <= new_chance <= 100:
            raise ValueError()
    except ValueError:
        await update.message.reply_text("❌ 0-100 ke beech likho")
        return
    alert_voice["chance"] = new_chance
    save_alert_voice()
    await update.message.reply_text(f"✅ Voice chance set: <b>{new_chance}%</b>", parse_mode="HTML")


# ---------------- /setmasterkey (Admin sets Free Server master key) ----------------
async def cmd_set_master_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Set the shared master key used by FREE servers only."""
    admin_id = update.effective_user.id
    if admin_id != ADMIN_ID:
        return

    parts = update.message.text.split(None, 1)
    if len(parts) < 2 or not parts[1].strip():
        current = get_master_key()
        shown = escape(str(current)) if current else "Not set"
        await update.message.reply_text(
            f"🔑 <b>Master Key (Free Server)</b>\n\n"
            f"Current: <code>{shown}</code>\n\n"
            f"<b>Change karne ke liye:</b>\n"
            f"<code>/setmasterkey &lt;KEY&gt;</code>\n\n"
            f"Example: <code>/setmasterkey SHADOW-FREE</code>",
            parse_mode="HTML",
        )
        return

    new_key = parts[1].strip()
    if len(new_key) < 3 or len(new_key) > 128 or any(ch in new_key for ch in "\r\n"):
        await update.message.reply_text("❌ Key 3 se 128 characters ki honi chahiye.")
        return

    master_key_data["key"] = new_key
    master_key_data["updated_at"] = datetime.now().isoformat()
    try:
        save_master_key()
    except Exception:
        await update.message.reply_text("❌ Master key save nahi hui. Logs check karein.")
        return

    # Never put the secret key itself in the activity log.
    log_admin(admin_id, "MASTER_KEY_SET", "Free Server master key updated")
    await update.message.reply_text(
        f"✅ <b>Free Server Master Key Set!</b>\n\n"
        f"🔑 <code>{escape(new_key)}</code>\n\n"
        f"✨ Ab sabhi FREE servers par yahi key milegi.\n"
        f"💎 Paid Server system par koi change nahi hua.",
        parse_mode="HTML",
    )


# ---------------- /masterkey (View Current Master Key) ----------------
async def cmd_master_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the current Free Server master key to the admin."""
    admin_id = update.effective_user.id
    if admin_id != ADMIN_ID:
        return

    current = get_master_key()
    if current:
        await update.message.reply_text(
            f"🔑 <b>Master Key (Free Server)</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
            f"🔐 Key: <code>{escape(str(current))}</code>\n\n"
            f"📌 Change: <code>/setmasterkey &lt;NEW_KEY&gt;</code>",
            parse_mode="HTML",
        )
    else:
        await update.message.reply_text(
            f"⚠️ <b>Master Key Not Set</b>\n\n"
            f"Set karo: <code>/setmasterkey &lt;KEY&gt;</code>\n"
            f"Example: <code>/setmasterkey SHADOW-FREE</code>",
            parse_mode="HTML",
        )


# ---------------- /delmasterkey (Admin deletes Free Server master key) ----------------
async def cmd_delete_master_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Delete the shared master key used by FREE servers only."""
    admin_id = update.effective_user.id
    if admin_id != ADMIN_ID:
        return

    if not get_master_key():
        await update.message.reply_text("⚠️ Free Server master key pehle se set nahi hai.")
        return

    master_key_data["key"] = None
    master_key_data["updated_at"] = datetime.now().isoformat()
    try:
        save_master_key()
    except Exception:
        await update.message.reply_text("❌ Master key delete nahi hui. Logs check karein.")
        return

    log_admin(admin_id, "MASTER_KEY_DELETE", "Free Server master key deleted")
    await update.message.reply_text(
        "✅ <b>Free Server Master Key Deleted!</b>\n\n"
        "Ab FREE server par master key nahi bheji jayegi.\n"
        "Nayi key set karne ke liye: <code>/setmasterkey &lt;KEY&gt;</code>\n"
        "💎 Paid Server system par koi change nahi hua.",
        parse_mode="HTML",
    )


# ---------------- /grant ----------------
async def cmd_grant(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id
    if ADMIN_ID and admin_id != ADMIN_ID:
        await update.message.reply_text("❌ Sirf admin.")
        return
    parts = update.message.text.split()
    reply_msg = update.message.reply_to_message
    if reply_msg and reply_msg.from_user:
        if len(parts) < 3:
            await update.message.reply_text("Usage: /grant &lt;GAME&gt; &lt;PLAN&gt; (reply) ya /grant &lt;ID&gt; &lt;GAME&gt; &lt;PLAN&gt;", parse_mode="HTML")
            return
        target_id = reply_msg.from_user.id
        target_username = reply_msg.from_user.username or reply_msg.from_user.first_name or str(target_id)
        game = parts[1].upper()
        plan_key = parts[2].lower()
    else:
        if len(parts) < 4:
            await update.message.reply_text("Usage: /grant &lt;USER_ID&gt; &lt;GAME&gt; &lt;PLAN&gt;", parse_mode="HTML")
            return
        try:
            target_id = int(parts[1])
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID")
            return
        target_username = str(target_id)
        game = parts[2].upper()
        plan_key = parts[3].lower()

    if game not in PAID_FILES:
        await update.message.reply_text(f"❌ Invalid game. Valid: {', '.join(PAID_FILES.keys())}", parse_mode="HTML")
        return
    plan = PAYMENT_PLANS.get(plan_key)
    if not plan:
        await update.message.reply_text(f"❌ Invalid plan. Valid: {', '.join(PAYMENT_PLANS.keys())}", parse_mode="HTML")
        return

    payment_id = generate_payment_id()
    auto_key = generate_key(game, plan_key)
    payments[payment_id] = {
        "user_id": target_id, "username": target_username, "game": game,
        "plan_key": plan_key, "plan_label": plan["label"], "amount": 0,
        "status": "approved", "key": auto_key, "key_sent": True,
        "granted_by_admin": True, "created_at": datetime.now().isoformat(),
    }
    save_payments()
    create_subscription(target_id, game, plan_key, plan["label"], key_value=auto_key)
    log_admin(admin_id, "GRANT", f"{target_id} → {game} {plan['label']}")
    time_left = format_time_remaining(subscriptions[subscription_id(target_id, game)]["expires_at"])

    await update.message.reply_text(
        f"✅ <b>Access Granted!</b>\n\n👤 {target_id}\n🎮 {game}\n📅 {plan['label']}\n"
        f"🔑 <code>{auto_key}</code>\n⏳ {time_left}",
        parse_mode="HTML"
    )

    delivered = []
    vid = VIP_VIDEOS.get(game)
    if vid and not vid.startswith("PLACEHOLDER"):
        try:
            await context.bot.send_video(chat_id=target_id, video=vid, caption=f"🎬 <b>{game}</b> — Steps Video", parse_mode="HTML")
            delivered.append("video")
        except Exception:
            pass
    file_id = PAID_FILES.get(game)
    if file_id and not file_id.startswith("PLACEHOLDER"):
        try:
            vip_prefix = f"<b>🎁 BONUS ACCESS — {plan['label']}</b>\n🆔 <code>{payment_id}</code>\n⏳ Valid for: <b>{time_left}</b>\n━━━━━━━━━━━━━━━━━━\n\n"
            await context.bot.send_document(chat_id=target_id, document=file_id, caption=get_pak_caption(game, prefix=vip_prefix), parse_mode="HTML")
            delivered.append("file")
        except Exception:
            pass
    try:
        await context.bot.send_message(
            chat_id=target_id,
            text=f"🎉 <b>Special Access Granted!</b>\n\n🆔 <code>{payment_id}</code>\n🎮 {game}\n📅 {plan['label']}\n⏳ {time_left}\n\n🔐 <b>Key:</b> <code>{auto_key}</code>\n\n✨ Sirf selected game ka VIP access active hai.",
            parse_mode="HTML"
        )
        delivered.append("key")
    except Exception:
        pass
    await update.message.reply_text(f"✅ Delivered: {', '.join(delivered) if delivered else '❌ nothing'}")


# ---------------- /resetvip ----------------
async def cmd_resetvip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Restart a user's VIP duration from now, including after expiry."""
    admin_id = update.effective_user.id
    if ADMIN_ID and admin_id != ADMIN_ID:
        await update.message.reply_text("❌ Sirf admin.")
        return

    parts = update.message.text.split()
    if len(parts) not in (3, 4):
        await update.message.reply_text(
            "Usage: <code>/resetvip USER_ID GAME [PLAN]</code>\n"
            "Example: <code>/resetvip 123456789 BGMI p_7d</code>\n"
            "PLAN optional hai; omit karne par user ka last known plan use hoga.",
            parse_mode="HTML",
        )
        return

    try:
        target_id = int(parts[1])
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID")
        return

    game = parts[2].upper()
    if game not in PAID_FILES:
        await update.message.reply_text(f"❌ Invalid game. Valid: {', '.join(PAID_FILES.keys())}")
        return

    storage_key = subscription_id(target_id, game)
    old_sub = subscriptions.get(storage_key, {})
    plan_key = parts[3].lower() if len(parts) == 4 else old_sub.get("plan_key")

    # If expiry cleanup already removed the old subscription, recover the plan
    # and key from the user's latest approved payment for this game.
    related = [pay for pay in payments.values()
               if str(pay.get("user_id")) == str(target_id)
               and pay.get("game") == game
               and pay.get("status") == "approved"]
    related.sort(key=lambda pay: pay.get("created_at", ""), reverse=True)
    latest = related[0] if related else {}
    if not plan_key:
        plan_key = latest.get("plan_key")

    plan = PAYMENT_PLANS.get(plan_key)
    if not plan or plan_key not in PLAN_DURATIONS:
        await update.message.reply_text(
            "❌ User ka previous plan nahi mila. Plan specify karein, jaise <code>p_7d</code>.",
            parse_mode="HTML",
        )
        return

    duration = PLAN_DURATIONS[plan_key]
    now = datetime.now()
    key_value = old_sub.get("key") or latest.get("key") or generate_key(game, plan_key)
    subscriptions[storage_key] = {
        "user_id": target_id,
        "game": game,
        "plan_key": plan_key,
        "plan_label": plan["label"],
        "key": key_value,
        "started_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=duration)).isoformat(),
        "duration_seconds": duration,
        "reset_by_admin": admin_id,
        "reset_at": now.isoformat(),
    }
    save_subscriptions()
    log_admin(admin_id, "RESET_VIP", f"{target_id} → {game} {plan_key}")
    time_left = format_time_remaining(subscriptions[storage_key]["expires_at"])

    await update.message.reply_text(
        f"✅ <b>VIP Reset Successful</b>\n\n"
        f"👤 User: <code>{target_id}</code>\n"
        f"🎮 Game: <b>{escape(game)}</b>\n"
        f"📅 Plan: <b>{escape(plan['label'])}</b>\n"
        f"⏳ New validity: <b>{time_left}</b>\n"
        f"🔑 Key: <code>{escape(str(key_value))}</code>",
        parse_mode="HTML",
    )
    try:
        await context.bot.send_message(
            chat_id=target_id,
            text=(f"✅ <b>Your VIP access has been reset by admin.</b>\n\n"
                  f"🎮 Game: <b>{escape(game)}</b>\n"
                  f"📅 Plan: <b>{escape(plan['label'])}</b>\n"
                  f"⏳ New validity: <b>{time_left}</b>\n"
                  f"🔑 Key: <code>{escape(str(key_value))}</code>"),
            parse_mode="HTML",
        )
    except Exception as e:
        logger.warning(f"VIP reset notification failed for {target_id}: {e}")


# ---------------- /revoke ----------------
async def cmd_revoke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.effective_user.id
    if ADMIN_ID and admin_id != ADMIN_ID:
        return
    parts = update.message.text.split()
    if len(parts) < 2:
        await update.message.reply_text(
            "Usage: <code>/revoke user &lt;id&gt; &lt;GAME&gt;</code> "
            "or <code>/revoke &lt;payment_id&gt;</code>\n"
            "GAME: BGMI, BGMI_AIR, PUBG_GLOBAL, BGMI_KR", parse_mode="HTML"
        )
        return
    if parts[1].lower() == "user" and len(parts) >= 3:
        try:
            uid = int(parts[2])
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID")
            return
        game = parts[3].upper() if len(parts) >= 4 else None
        if game and game not in PAID_FILES:
            await update.message.reply_text(f"❌ Invalid game. Valid: {', '.join(PAID_FILES.keys())}")
            return
        matched = [k for k, sub in subscriptions.items()
                   if int(sub.get("user_id", 0)) == uid and (not game or sub.get("game") == game)]
        for key in matched:
            subscriptions.pop(key, None)
        save_subscriptions()
        log_admin(admin_id, "REVOKE_USER", f"{uid} / {game or 'ALL GAMES'}")
        if matched:
            await update.message.reply_text(
                f"✅ VIP access revoked for <code>{uid}</code> — <b>{escape(game or 'ALL GAMES')}</b>",
                parse_mode="HTML"
            )
            try:
                await context.bot.send_message(chat_id=uid,
                    text=f"❌ Your VIP access for {game or 'all games'} has been revoked. Contact admin.")
            except Exception:
                pass
        else:
            await update.message.reply_text("❌ No matching active VIP access found.")
        return

    payment_id = parts[1].strip().upper()
    payment = payments.get(payment_id)
    if not payment:
        await update.message.reply_text(f"❌ {payment_id} not found")
        return
    if payment.get("status") == "revoked":
        await update.message.reply_text("⚠️ Already revoked")
        return
    payment["status"] = "revoked"
    save_payments()
    uid, game = payment["user_id"], payment.get("game")
    current_sub = subscriptions.get(subscription_id(uid, game)) if game else None
    # Revoking an older payment must not remove a newer active key for the same game.
    if current_sub and current_sub.get("key") == payment.get("key"):
        subscriptions.pop(subscription_id(uid, game), None)
        save_subscriptions()
    log_admin(admin_id, "REVOKE", payment_id)
    await update.message.reply_text(f"✅ Revoked: <code>{payment_id}</code> ({escape(str(game))})", parse_mode="HTML")
    try:
        await context.bot.send_message(chat_id=uid,
            text=f"❌ VIP access for {game} was revoked.\nPayment: {payment_id}")
    except Exception:
        pass


# ---------------- /granted /subs ----------------
async def cmd_granted(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    granted = [(pid, pay) for pid, pay in payments.items()
               if pay.get("granted_by_admin") and pay.get("status") == "approved"]
    if not granted:
        await update.message.reply_text("✅ Koi granted access nahi hai")
        return
    lines = ["🎁 <b>Granted Game-wise Access:</b>"]
    for pid, pay in granted:
        sub = get_active_subscription(pay["user_id"], pay["game"])
        status = "✅ Active" if sub else "❌ Expired / Revoked"
        left = format_time_remaining(sub["expires_at"]) if sub else "-"
        lines.append(f"\n<code>{pid}</code> — <code>{pay['user_id']}</code>\n"
                     f"{escape(pay['game'])} / {escape(pay['plan_label'])} / {status} ({left})")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")


async def cmd_subs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if ADMIN_ID and user_id != ADMIN_ID:
        return
    active = []
    for sub in list(subscriptions.values()):
        try:
            if datetime.fromisoformat(sub["expires_at"]) > datetime.now():
                active.append(sub)
        except Exception:
            pass
    if not active:
        await update.message.reply_text("✅ No active subscriptions")
        return
    lines = ["🎁 <b>Active Game-wise VIP Subscriptions:</b>"]
    for sub in sorted(active, key=lambda x: (x.get("user_id", 0), x.get("game", ""))):
        left = format_time_remaining(sub["expires_at"])
        lines.append(f"\n👤 <code>{sub.get('user_id')}</code> — <b>{escape(str(sub.get('game','')))}</b>\n"
                     f"📅 {escape(str(sub['plan_label']))} — ⏳ {left}\n"
                     f"🔑 <code>{escape(str(sub.get('key') or 'N/A'))}</code>")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")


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
        f"✅ <b>{kind} ID</b>\n\n📄 <code>{name}</code>\n📊 {size:.2f} MB\n\n🔑 <code>{obj.file_id}</code>",
        parse_mode="HTML"
    )


# ---------------- BOT COMMAND MENU ----------------
async def setup_commands(app):
    from telegram import BotCommand, BotCommandScopeChat, BotCommandScopeDefault
    user_commands = [
        BotCommand("start", "🚀 Bot start karein"),
        BotCommand("mykey", "🔑 Apni subscription aur keys"),
        BotCommand("referral", "🎁 Refer & Earn"),
        BotCommand("about", "ℹ️ About this bot"),
    ]
    admin_commands = user_commands + [
        BotCommand("key", "🔐 Manual key bhejo"),
        BotCommand("pending", "⏳ Pending payments"),
        BotCommand("alert", "📢 Broadcast message"),
        BotCommand("users", "👥 Stats"),
        BotCommand("save", "💾 File ID capture"),
        BotCommand("savealertvoice", "🎤 Voice save"),
        BotCommand("removealertvoice", "🔇 Voice remove"),
        BotCommand("voicechance", "🎲 Voice chance 0-100"),
        BotCommand("setmasterkey", "🔑 Free server master key set karo"),
        BotCommand("masterkey", "🔑 Current master key dekho"),
        BotCommand("delmasterkey", "🗑 Free server master key delete karo"),
        BotCommand("grant", "🎁 Paid access do"),
        BotCommand("resetvip", "🔄 VIP expiry reset karo"),
        BotCommand("revoke", "❌ Access revoke"),
        BotCommand("granted", "📋 Granted users"),
        BotCommand("subs", "🎁 Active subs"),
        BotCommand("coupon", "🎟 Coupon management"),
        BotCommand("tickets", "📞 Support tickets"),
        BotCommand("reply", "💬 Reply to ticket"),
        BotCommand("ban", "🚫 Ban user"),
        BotCommand("unban", "✅ Unban user"),
        BotCommand("bans", "🚫 Banned list"),
        BotCommand("activity", "📋 Admin activity log"),
    ]
    try:
        await app.bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())
        if ADMIN_ID:
            await app.bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=ADMIN_ID))
        logger.info("✅ Commands set")
    except Exception as e:
        logger.error(f"set_my_commands failed: {e}")


# ---------------- MAIN ----------------
def main():
    if not BOT_TOKEN:
        raise SystemExit("❌ BOT_TOKEN missing!")
    if not ADMIN_ID:
        raise SystemExit("❌ ADMIN_ID missing or invalid! Set your Telegram numeric user ID in .env")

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
    app.add_handler(CommandHandler("setmasterkey", cmd_set_master_key))
    app.add_handler(CommandHandler("masterkey", cmd_master_key))
    app.add_handler(CommandHandler("delmasterkey", cmd_delete_master_key))
    app.add_handler(CommandHandler("grant", cmd_grant))
    app.add_handler(CommandHandler("resetvip", cmd_resetvip))
    app.add_handler(CommandHandler("revoke", cmd_revoke))
    app.add_handler(CommandHandler("granted", cmd_granted))
    app.add_handler(CommandHandler("subs", cmd_subs))
    app.add_handler(CommandHandler("coupon", cmd_coupon))
    app.add_handler(CommandHandler("tickets", cmd_tickets))
    app.add_handler(CommandHandler("reply", cmd_reply))
    app.add_handler(CommandHandler("ban", cmd_ban))
    app.add_handler(CommandHandler("unban", cmd_unban))
    app.add_handler(CommandHandler("bans", cmd_bans))
    app.add_handler(CommandHandler("activity", cmd_activity))
    app.add_handler(CommandHandler("referral", cmd_referral))
    app.add_handler(CommandHandler("about", cmd_about))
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

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_input))

    app.add_error_handler(error_handler)

    # Reminder job — every 30 minutes
    if app.job_queue:
        app.job_queue.run_repeating(reminder_job, interval=1800, first=60)

    logger.info("🤖 Bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
