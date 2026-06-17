#!/usr/bin/env python3
"""
Come App Telegram Bot
Exact GoPlay structure + Come API
"""

import logging
import asyncio
import os
import urllib.request
import urllib.parse
import time
import re
import json
import random
import string
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters, ConversationHandler

# Bot Token
BOT_TOKEN = "8739298315:AAF6zDj00Ui4ANZZK-FVEN7GpUPLpE6M5OY"

# Channel to join
CHANNEL_USERNAME = "hydraairdrops"
CHANNEL_LINK = "https://t.me/hydraairdrops"

# Admin ID
ADMIN_ID = 6233933672

# Setup logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Conversation states
WAITING_REFERRAL_CODE = 1

# Store user data
user_data = {}

# SSL bypass for Termux
import ssl
ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE

# ==================== REFERRAL BOT CLASS ====================

class SuperFastReferralBot:
      def __init__(self, referral_code, target=5):
                self.referral_code = referral_code
                self.target = target
                self.attempt_count = 0
                self.success_count = 0
                self.failed_count = 0
                self.lock = threading.Lock()
                self.running = True
                self.current_status = "Initializing..."
                self.last_attempt_msg = ""

      def generate_random_device_id(self):
                chars = string.ascii_lowercase + string.digits
                return ''.join(random.choices(chars, k=32))

      def generate_random_ip(self):
                return f"{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}"

      def get_random_user_agent(self):
                return "Mozilla/5.0 (Linux; Android 15; V2315 Build/AP3A.240905.015.A2_CS) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.7778.217 Mobile Safari/537.36"

      def create_temp_email(self):
                try:
                              url = "https://api.mail.tm/domains"
                              req = urllib.request.Request(url)
                              with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                                                domains = json.loads(resp.read().decode())
                                                if domains and domains.get('hydra:member'):
                                                                      domain = domains['hydra:member'][0]['domain']
                                                                      import uuid
                                                                      email = f"{uuid.uuid4().hex[:12]}@{domain}"
                                                                      password = "Temp@123456"
                                                                      create_url = "https://api.mail.tm/accounts"
                                                                      payload = json.dumps({"address": email, "password": password}).encode()
                                                                      req = urllib.request.Request(create_url, data=payload, method='POST')
                                                                      req.add_header('Content-Type', 'application/json')
                                                                      with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                                                                                                if resp.status == 201:
                                                                                                                              login_url = "https://api.mail.tm/token"
                                                                                                                              login_payload = json.dumps({"address": email, "password": password}).encode()
                                                                                                                              req = urllib.request.Request(login_url, data=login_payload, method='POST')
                                                                                                                              req.add_header('Content-Type', 'application/json')
                                                                                                                              with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                                                                                                                                                                data = json.loads(resp.read().decode())
                                                                                                                                                                token = data.get('token')
                                                                                                                                                                return email, token
                                                                                                  except Exception as e:
                                                                                    pass
                                                          return None, None

                      def get_messages(self, token):
                                if not token:
                                              return []
                                          try:
                                                        url = "https://api.mail.tm/messages"
                                                        req = urllib.request.Request(url)
                                                        req.add_header('Authorization', f'Bearer {token}')
                                                        with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                                                                          data = json.loads(resp.read().decode())
                                                                          return data.get('hydra:member', [])
                                                                  except:
                                                        pass
                                return []

    def get_message_content(self, msg_id, token):
              if not token:
                            return None
                        try:
                                      url = f"https://api.mail.tm/messages/{msg_id}"
                                      req = urllib.request.Request(url)
                                      req.add_header('Authorization', f'Bearer {token}')
                                      with urllib.request.urlopen(req, timeout=8, context=ssl_ctx) as resp:
                                                        return json.loads(resp.read().decode())
                                                except:
            pass
        return None

    def extract_otp(self, text):
              if not text:
                            return None
        patterns = [
                      r'\b(\d{6})\b',
                      r'verification code[:\s]*(\d{6})',
                      r'OTP[:\s]*(\d{6})',
                      r'code[:\s]*(\d{6})',
                      r'is\s*(\d{6})',
                      r'>(\d{6})<<',
        ]
        for pattern in patterns:
                      match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                              return match.group(1)
        numbers = re.findall(r'\b\d{6}\b', text)
        if numbers:
                      return numbers[0]
        return None

    def send_otp(self, email, device_id):
              url = "https://web-in.comewindnet.com/services/user/auth/v1/sendCode"
        payload = json.dumps({
                      "account": email,
                      "deviceId": device_id,
                      "loginType": 2,
                      "phoneCountryCode": "",
                      "cfToken": ""
        })
        headers = {
                      "Host": "web-in.comewindnet.com",
                      "x-ip-country": "IN",
                      "x-package-name": "com.comewindnet.app",
                      "x-lang": "en-US",
                      "user-agent": self.get_random_user_agent(),
                      "X-Forwarded-For": self.generate_random_ip(),
                      "accept": "application/json, text/plain, */*",
                      "content-type": "application/json",
                      "x-region": "IN",
                      "origin": "https://web-in.comewindnet.com",
                      "referer": "https://web-in.comewindnet.com/en/login"
        }
        try:
                      req = urllib.request.Request(url, data=payload.encode(), method='POST')
            for k, v in headers.items():
                              req.add_header(k, v)
            with urllib.request.urlopen(req, timeout=10, context=ssl_ctx) as resp:
                              if resp.status == 200:
                                                    result = json.loads(resp.read().decode())
                                                    if result.get('code') == 0 or result.get('msg') == 'success':
                                                                              return True
                                                              except:
            pass
        return False

    def verify_otp(self, email, otp, device_id):
              url = "https://web-in.comewindnet.com/services/user/auth/v1/loginWithCode"
        payload = json.dumps({
                      "account": email,
                      "code": otp,
                      "deviceId": device_id,
                      "deviceInfo": self.get_random_user_agent(),
                      "inviteCode": self.referral_code,
                      "loginDeviceType": "2",
                      "loginType": 2,
                      "countryCode": "IN",
                      "phoneCountryCode": "",
                      "cfToken": "",
                      "attributeUuid": "",
                      "distinctId": device_id
        })
        headers = {
                      "Host": "web-in.comewindnet.com",
                      "x-ip-country": "IN",
                      "x-package-name": "com.comewindnet.app",
                      "x-lang": "en-US",
                      "user-agent": self.get_random_user_agent(),
                      "X-Forwarded-For": self.generate_random_ip(),
                      "accept": "application/json, text/plain, */*",
                      "content-type": "application/json",
                      "x-region": "IN",
                      "origin": "https://web-in.comewindnet.com",
                      "referer": "https://web-in.comewindnet.com/en/login"
        }
        try:
                      req = urllib.request.Request(url, data=payload.encode(), method='POST')
            for k, v in headers.items():
                              req.add_header(k, v)
            with urllib.request.urlopen(req, timeout=10, context=ssl_ctx) as resp:
                              if resp.status == 200:
                                                    result = json.loads(resp.read().decode())
                    if result.get('data') and result['data'].get('accessToken'):
                                              return True
elif result.get('code') == 0:
                        return True
        except:
            pass
        return False

    def run_single_attempt(self, attempt_num):
              device_id = self.generate_random_device_id()
        self.current_status = f"Attempt #{attempt_num}: Creating email..."

        email, token = self.create_temp_email()
        if not email or not token:
                      with self.lock:
                                        self.failed_count += 1
                self.attempt_count += 1
            self.last_attempt_msg = f"[FAIL] Attempt #{attempt_num}: Email failed"
            return False, "Email creation failed"

        self.current_status = f"Attempt #{attempt_num}: Sending OTP..."
        if not self.send_otp(email, device_id):
                      with self.lock:
                                        self.failed_count += 1
                self.attempt_count += 1
            self.last_attempt_msg = f"[FAIL] Attempt #{attempt_num}: OTP send failed"
            return False, "OTP send failed"

        self.current_status = f"Attempt #{attempt_num}: Waiting for OTP..."
        otp = None
        for i in range(20):
                      if not self.running:
                                        break
            time.sleep(1.5)
            self.current_status = f"Attempt #{attempt_num}: Checking email ({i+1}/20)..."
            messages = self.get_messages(token)
            if messages:
                              for msg in messages:
                                                    msg_id = msg.get('id')
                    content = self.get_message_content(msg_id, token)
                    if content:
                                              body = content.get('html', [{}])[0] if content.get('html') else content.get('text', '')
                        if isinstance(body, dict):
                                                      body = body.get('body', '')
                                                  subject = content.get('subject', '')
                        text = f"{subject} {body}"
                        otp = self.extract_otp(text)
                        if otp:
                                                      break
                                          if otp:
                                                                break

        if not otp:
                      with self.lock:
                                        self.failed_count += 1
                self.attempt_count += 1
            self.last_attempt_msg = f"[FAIL] Attempt #{attempt_num}: OTP timeout"
            return False, "OTP timeout"

        self.current_status = f"Attempt #{attempt_num}: Verifying OTP..."
        if self.verify_otp(email, otp, device_id):
                      with self.lock:
                                        self.success_count += 1
                self.attempt_count += 1
            self.last_attempt_msg = f"[SUCCESS] Attempt #{attempt_num}: Success!"
            with open('referral_success.txt', 'a') as f:
                              f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Code: {self.referral_code} | Success #{self.success_count}/{self.target} | Email: {email}\n")
            return True, "Success"
else:
            with self.lock:
                              self.failed_count += 1
                self.attempt_count += 1
            self.last_attempt_msg = f"[FAIL] Attempt #{attempt_num}: Verification failed"
            return False, "Verification failed"

    def run_until_target(self, progress_callback=None):
              attempt_num = 0
        with ThreadPoolExecutor(max_workers=5) as executor:
                      while self.success_count < self.target and self.running:
                                        futures = []
                needed = self.target - self.success_count
                for _ in range(needed):
                                      attempt_num += 1
                    futures.append(executor.submit(self.run_single_attempt, attempt_num))

                for future in as_completed(futures):
                                      if not self.running:
                                                                break
                                                            try:
                                                                                      success, msg = future.result()
                                                                                  except:
                        pass

                if self.success_count < self.target and self.running:
                                      time.sleep(1)

        return self.success_count >= self.target


# ==================== TELEGRAM BOT HANDLERS ====================

async def check_channel_membership(user_id: int, bot: Bot) -> bool:
      try:
                member = await bot.get_chat_member(f"@{CHANNEL_USERNAME}", user_id)
                return member.status in ['member', 'administrator', 'creator']
except Exception as e:
          logger.error(f"Error checking membership: {e}")
          return False


  async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name

    is_admin = user_id == ADMIN_ID
    is_member = await check_channel_membership(user_id, context.bot)

    if not is_member:
              keyboard = [
                            [InlineKeyboardButton("[CHANNEL] Join Channel", url=CHANNEL_LINK)],
                            [InlineKeyboardButton("[SUCCESS] I have Joined", callback_data="check_join")]
              ]
              reply_markup = InlineKeyboardMarkup(keyboard)

        welcome_text = f"""
        Welcome {user_name}!

        Come Referral Bot

        Features:
        - Auto 5 Referrals
        - Temp Email Creation
        - Auto OTP Fetch
        - Fast & Reliable

        You must join our channel first!
                """
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')
        return ConversationHandler.END
else:
        return await show_main_menu(update, context, is_admin)


async def show_main_menu(update_or_query, context: ContextTypes.DEFAULT_TYPE, is_admin=False):
      user_id = update_or_query.effective_user.id
      user_name = update_or_query.effective_user.first_name

    keyboard = [
              [InlineKeyboardButton("[START] Start Referral", callback_data="start_referral")],
              [InlineKeyboardButton("[STATS] My Stats", callback_data="my_stats")],
              [InlineKeyboardButton("[CHANNEL] Join Channel", url=CHANNEL_LINK)]
    ]

    if is_admin:
              keyboard.append([InlineKeyboardButton("[ADMIN] Admin Panel", callback_data="admin_panel")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    menu_text = f"""
    Welcome back, {user_name}!

    You have successfully joined the channel!

    What would you like to do?
        """

    if isinstance(update_or_query, Update):
              await update_or_query.message.reply_text(menu_text, reply_markup=reply_markup, parse_mode='Markdown')
else:
          await update_or_query.edit_message_text(menu_text, reply_markup=reply_markup, parse_mode='Markdown')

    return ConversationHandler.END


async def check_join_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      query = update.callback_query
      await query.answer()

    user_id = query.from_user.id
    is_member = await check_channel_membership(user_id, context.bot)

    if is_member:
              try:
                            await query.message.delete()
                        except:
            pass

        success_msg = await context.bot.send_message(
                      chat_id=user_id,
                      text="[SUCCESS] Successfully Joined!\n\nWelcome to the bot!"
        )
        await asyncio.sleep(3)
        try:
                      await success_msg.delete()
                  except:
            pass

        is_admin = user_id == ADMIN_ID
        return await show_main_menu(update, context, is_admin)
else:
        await query.answer("[FAIL] You haven't joined the channel yet!", show_alert=True)
        return ConversationHandler.END


async def start_referral_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    is_member = await check_channel_membership(user_id, context.bot)
    if not is_member:
              await query.edit_message_text(
                  "[FAIL] You left the channel!\n\nPlease join again to use the bot.",
                  reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("[CHANNEL] Join Channel", url=CHANNEL_LINK)]]),
                  parse_mode='Markdown'
    )
        return ConversationHandler.END

    await query.edit_message_text(
              "Enter Your Referral Code\n\n"
              "Please send your Come referral code.\n"
              "Example: `ABC123`",
              parse_mode='Markdown'
    )

    return WAITING_REFERRAL_CODE


async def referral_code_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      user_id = update.effective_user.id
    referral_code = update.message.text.strip()

    is_member = await check_channel_membership(user_id, context.bot)
    if not is_member:
              await update.message.reply_text(
                  "[FAIL] You left the channel!\n\nPlease join again to use the bot.",
                  reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("[CHANNEL] Join Channel", url=CHANNEL_LINK)]])
    )
        return ConversationHandler.END

    if user_id in user_data and user_data[user_id].get('bot_instance') and user_data[user_id]['bot_instance'].running:
              await update.message.reply_text("[WARNING] A referral process is already running for you. Please wait for it to complete.")
        return ConversationHandler.END

    bot = SuperFastReferralBot(referral_code, target=5)
    user_data[user_id] = {
              'referral_code': referral_code,
              'bot_instance': bot,
              'status': 'running'
    }

    status_msg = await update.message.reply_text(
              f"[START] **Starting Referral Process**\n\n"
              f"[CODE] Code: `{referral_code}`\n"
              f"[TARGET] Target: 5 Successful Referrals\n"
              f"[SUCCESS] Success: 0/5\n"
              f"[ATTEMPTS] Attempts: 0\n"
              f"[FAIL] Failed: 0\n"
              f"[STATUS] Status: Initializing...",
              parse_mode='Markdown'
    )

    def run_referral():
              bot.run_until_target()

    threading.Thread(target=run_referral, daemon=True).start()

    async def update_status():
              last_success = -1
        last_attempts = -1
        last_failed = -1
        last_status = ""

        while bot.running:
                      await asyncio.sleep(2)
                      if bot.success_count == bot.target:
                                        break

            if (bot.success_count != last_success or 
                                bot.attempt_count != last_attempts or 
                                bot.failed_count != last_failed or 
                                bot.current_status != last_status):

                                                  last_success = bot.success_count
                                                  last_attempts = bot.attempt_count
                                                  last_failed = bot.failed_count
                                                  last_status = bot.current_status

                status_text = (
                                      f"[START] **Referral Process Running**\n\n"
                                      f"[CODE] Code: `{referral_code}`\n"
                                      f"[TARGET] Target: 5 Successful Referrals\n"
                                      f"[SUCCESS] Success: {bot.success_count}/5\n"
                                      f"[ATTEMPTS] Attempts: {bot.attempt_count}\n"
                                      f"[FAIL] Failed: {bot.failed_count}\n"
                                      f"[STATUS] Status: {bot.current_status}\n"
                                      f"{bot.last_attempt_msg}"
                )
                try:
                                      await status_msg.edit_text(status_text, parse_mode='Markdown')
except Exception as e:
                    pass

        bot.running = False
        user_data[user_id]['status'] = 'completed' if bot.success_count >= bot.target else 'failed'

        if bot.success_count >= bot.target:
                      final_text = (
                                        f"*** **TARGET COMPLETED!** ***\n\n"
                                        f"[USER] User ID: {user_id}\n"
                                        f"[SUCCESS] Referral Code: `{referral_code}`\n"
                                        f"[TARGET] Target: 5\n"
                                        f"[ATTEMPTS] Attempts: {bot.attempt_count}\n"
                                        f"[SUCCESS] Success: {bot.success_count}/5\n"
                                        f"[FAIL] Failed: {bot.failed_count}\n"
                                        f"{'='*30}\n"
                                        f"[INFO] **All 5 referrals completed successfully!**"
                      )
else:
            final_text = (
                              f"[WARNING] **TARGET INCOMPLETE** [WARNING]\n\n"
                              f"[USER] User ID: {user_id}\n"
                              f"[SUCCESS] Referral Code: `{referral_code}`\n"
                              f"[TARGET] Target: 5\n"
                              f"[ATTEMPTS] Attempts: {bot.attempt_count}\n"
                              f"[SUCCESS] Success: {bot.success_count}/5\n"
                              f"[FAIL] Failed: {bot.failed_count}\n"
                              f"{'='*30}\n"
                              f"[FAIL] Only {bot.success_count} out of 5 completed."
            )

        keyboard = [
                      [InlineKeyboardButton("[START] Start New Referral", callback_data="start_referral")],
                      [InlineKeyboardButton("[STATS] My Stats", callback_data="my_stats")],
                      [InlineKeyboardButton("[CHANNEL] Join Channel", url=CHANNEL_LINK)]
        ]

        if user_id == ADMIN_ID:
                      keyboard.append([InlineKeyboardButton("[ADMIN] Admin Panel", callback_data="admin_panel")])

        reply_markup = InlineKeyboardMarkup(keyboard)

        try:
                      await status_msg.edit_text(final_text, parse_mode='Markdown')
                      await context.bot.send_message(
                          chat_id=user_id,
                          text="[MENU] **What next?**",
                          reply_markup=reply_markup,
                          parse_mode='Markdown'
                      )
except Exception as e:
            logger.error(f"Error sending final message: {e}")

    asyncio.create_task(update_status())
    return ConversationHandler.END


async def my_stats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    stats = user_data.get(user_id)

    if not stats:
              await query.edit_message_text(
                  "[STATS] **Your Stats**\n\nNo active referral session found.",
                  reply_markup=InlineKeyboardMarkup([[
                                    InlineKeyboardButton("[START] Start Referral", callback_data="start_referral")
                  ]]),
                  parse_mode='Markdown'
    )
        return ConversationHandler.END

    bot_obj = stats.get('bot_instance')
    status_emoji = "[SUCCESS]" if stats.get('status') == 'completed' else "[FAIL]"

    if bot_obj:
              stats_text = (
                  f"[STATS] **Your Stats**\n\n"
                  f"[CODE] Code: `{stats.get('referral_code', 'N/A')}`\n"
                  f"{status_emoji} Status: {stats.get('status', 'N/A').upper()}\n"
                  f"[SUCCESS] Success: {bot_obj.success_count}/5\n"
                  f"[FAIL] Failed: {bot_obj.failed_count}\n"
                  f"[ATTEMPTS] Attempts: {bot_obj.attempt_count}"
    )
else:
        stats_text = (
                      f"[STATS] **Your Stats**\n\n"
                      f"[CODE] Code: `{stats.get('referral_code', 'N/A')}`\n"
                      f"{status_emoji} Status: {stats.get('status', 'N/A').upper()}"
        )

    keyboard = [
              [InlineKeyboardButton("[START] Start New Referral", callback_data="start_referral")],
              [InlineKeyboardButton("[BACK] Back to Menu", callback_data="back_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(stats_text, reply_markup=reply_markup, parse_mode='Markdown')
    return ConversationHandler.END


async def admin_panel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    if user_id != ADMIN_ID:
              await query.answer("[FAIL] You are not authorized!", show_alert=True)
        return ConversationHandler.END

    total_users = len(user_data)
    total_success = sum(1 for u in user_data.values() if u.get('status') == 'completed')

    admin_text = (
              f"[ADMIN] **Admin Panel**\n\n"
              f"[USER] Admin ID: `{ADMIN_ID}`\n"
              f"[USER] Total Users: {total_users}\n"
                    f"[SUCCESS] Successful Referrals: {total_success}\n\n"
              f"[CHANNEL] Channel: @{CHANNEL_USERNAME}"
    )

    keyboard = [
              [InlineKeyboardButton("[STATS] View All Users", callback_data="view_users")],
              [InlineKeyboardButton("[ATTEMPTS] Broadcast", callback_data="broadcast")],
              [InlineKeyboardButton("[BACK] Back to Menu", callback_data="back_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(admin_text, reply_markup=reply_markup, parse_mode='Markdown')
    return ConversationHandler.END


async def back_menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    is_admin = user_id == ADMIN_ID
    return await show_main_menu(query, context, is_admin)



async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
      await update.message.reply_text("[FAIL] Operation cancelled.")
    return ConversationHandler.END


def main() -> None:
      try:
                app = Application.builder().token(BOT_TOKEN).build()

        conv_handler = ConversationHandler(
                      entry_points=[
                                        CommandHandler("start", start),
                                        CallbackQueryHandler(start_referral_callback, pattern="^start_referral$")
                      ],
                      states={
                                        WAITING_REFERRAL_CODE: [
                                                              MessageHandler(filters.TEXT & ~filters.COMMAND, referral_code_message_handler)
                                        ]
                      },
                      fallbacks=[CommandHandler("cancel", cancel)]
        )

        app.add_handler(conv_handler)
        app.add_handler(CallbackQueryHandler(check_join_callback, pattern="^check_join$"))
        app.add_handler(CallbackQueryHandler(my_stats_callback, pattern="^my_stats$"))
        app.add_handler(CallbackQueryHandler(admin_panel_callback, pattern="^admin_panel$"))
        app.add_handler(CallbackQueryHandler(back_menu_callback, pattern="^back_menu$"))

        logger.info("Bot started...")
        app.run_polling()
except Exception as e:
        logger.error(f"Critical error: {e}")

if __name__ == '__main__':
      main()
  
