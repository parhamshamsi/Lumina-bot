import logging

import telebot
from telebot.apihelper import ApiTelegramException
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from ai_service import (
    analyze_match,
    analyze_profile,
    plan_search_query,
    search_web,
    synthesize_web_discovery,
)
from charts import generate_comparison_chart, generate_radar_chart
from config import BOT_THREADED, TELEGRAM_BOT_TOKEN, validate_config
from database import (
    get_latest_user_profile,
    get_user_history,
    get_user_test_profile,
    init_db,
    save_test_result,
)
from questions import BUTTON_TO_TEST, EXPLORE_CONFIGS, QUESTION_BANK, TEST_INTRO, TEST_NAMES
from scoring import calculate_scores, format_scores_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("lumina")

TELEGRAM_CAPTION_LIMIT = 1024

bot = None
BOT_USERNAME = ""
user_sessions = {}


def get_progress_bar(current, total):
    filled_len = int(10 * current // total)
    bar = "█" * filled_len + "░" * (10 - filled_len)
    return f"[{bar}] {current}/{total}"


def get_main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(KeyboardButton("🧠 آزمون معماری ذهن"), KeyboardButton("🎭 تایپ شخصیتی"))
    markup.add(KeyboardButton("🤝 تحلیل نقش و رفتار تیمی"), KeyboardButton("🔎 کاوش بر اساس تیپ من"))
    return markup


def get_explore_markup():
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🌟 هم‌تایپ‌های تاریخی", callback_data="explore_history"),
        InlineKeyboardButton("💼 مسیرهای شغلی", callback_data="explore_career"),
        InlineKeyboardButton("🎬 فیلم‌های هم‌فاز", callback_data="explore_movie"),
        InlineKeyboardButton("📚 کتاب‌های هم‌فاز", callback_data="explore_book"),
    )
    return markup


def safe_send_message(chat_id, text, reply_markup=None, parse_mode="Markdown"):
    try:
        return bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
    except ApiTelegramException:
        return bot.send_message(chat_id, text, reply_markup=reply_markup)


def safe_edit_message(text, chat_id, message_id, reply_markup=None, parse_mode="Markdown"):
    try:
        return bot.edit_message_text(
            text,
            chat_id,
            message_id,
            reply_markup=reply_markup,
            parse_mode=parse_mode,
        )
    except ApiTelegramException:
        return bot.edit_message_text(text, chat_id, message_id, reply_markup=reply_markup)


def safe_send_photo_with_text(chat_id, image_buf, caption, reply_markup=None):
    image_buf.seek(0)
    if len(caption) <= TELEGRAM_CAPTION_LIMIT:
        try:
            bot.send_photo(chat_id, photo=image_buf, caption=caption, parse_mode="Markdown", reply_markup=reply_markup)
            return
        except ApiTelegramException:
            image_buf.seek(0)
            bot.send_photo(chat_id, photo=image_buf, caption=caption, reply_markup=reply_markup)
            return

    image_buf.seek(0)
    bot.send_photo(chat_id, photo=image_buf, caption="🔮 نمودار اختصاصی شما آماده شد! تحلیل کامل در پیام بعدی 👇")
    safe_send_message(chat_id, caption, reply_markup=reply_markup)


def register_handlers():
    @bot.message_handler(commands=["history"])
    def handle_history(message):
        entries = get_user_history(message.chat.id, limit=5)
        if not entries:
            bot.send_message(
                message.chat.id,
                "هنوز هیچ آزمونی ثبت نکرده‌ای! از منوی زیر یکی از آزمون‌ها را شروع کن.",
                reply_markup=get_main_menu(),
            )
            return

        lines = ["📜 *آخرین آزمون‌های ثبت‌شده شما:*", ""]
        for idx, item in enumerate(entries, 1):
            test_label = TEST_NAMES.get(item["test_type"], item["test_type"])
            scores = item["scores"] or calculate_scores(item["tags"], item["test_type"])
            top_axes = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:2]
            top_str = " | ".join(f"{k}: {v}/10" for k, v in top_axes)
            lines.append(f"{idx}. *{test_label}* ({item['date_taken']})\n   برترین محورها: {top_str}")

        safe_send_message(message.chat.id, "\n".join(lines), reply_markup=get_main_menu())

    @bot.message_handler(func=lambda message: message.text == "🔎 کاوش بر اساس تیپ من")
    def handle_explore_menu_button(message):
        profile = get_latest_user_profile(message.chat.id)
        if not profile:
            bot.send_message(
                message.chat.id,
                "⚠️ هنوز هیچ آزمونی نداده‌ای! اول یکی از آزمون‌های منو رو کامل کن تا بتونم بر اساس تیپت جستجو کنم.",
                reply_markup=get_main_menu(),
            )
            return
        bot.send_message(
            message.chat.id,
            "🔎 بر اساس آخرین پروفایل ثبت‌شده‌ات، دوست داری توی وب دنبال چی بگردم؟",
            reply_markup=get_explore_markup(),
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith("explore_"))
    def handle_explore_callbacks(call):
        bot.answer_callback_query(call.id)
        chat_id = call.message.chat.id
        profile = get_latest_user_profile(chat_id)
        if not profile:
            bot.send_message(chat_id, "⚠️ پروفایلی در دیتابیس یافت نشد. لطفاً دوباره آزمون بده.")
            return

        if call.data == "explore_menu":
            bot.send_message(
                chat_id,
                "🔎 بر اساس پروفایلت، دوست داری توی وب دنبال چی بگردم؟",
                reply_markup=get_explore_markup(),
            )
            return

        category = call.data.replace("explore_", "", 1)
        if category not in EXPLORE_CONFIGS:
            return

        test_type, tags, saved_scores = profile
        scores = saved_scores or calculate_scores(tags, test_type)
        config = EXPLORE_CONFIGS[category]

        status_msg = safe_send_message(
            chat_id,
            "🧭 *[قدم ۱ از ۳]* در حال خواندن پروفایل شما و ساخت عبارت جستجو...",
        )
        try:
            search_query = plan_search_query(test_type, tags, scores, category)
            safe_edit_message(
                f"🔍 *[قدم ۲ از ۳]* در حال جستجو در وب...\n🔎 عبارت جستجو: `{search_query}`",
                chat_id,
                status_msg.message_id,
            )

            web_data = search_web(search_query)
            safe_edit_message(
                "✍️ *[قدم ۳ از ۳]* در حال آماده‌سازی نتایج بر اساس پروفایل شما...",
                chat_id,
                status_msg.message_id,
            )

            report = synthesize_web_discovery(tags, scores, web_data, category)
            safe_edit_message(
                f"{config['title']}:\n\n{report}",
                chat_id,
                status_msg.message_id,
            )
        except Exception as exc:
            logger.exception("Web discovery failed")
            safe_edit_message(
                f"❌ خطایی در جستجو و تحلیل رخ داد: {exc}",
                chat_id,
                status_msg.message_id,
                parse_mode=None,
            )

    @bot.message_handler(commands=["start"])
    def send_welcome(message):
        parts = (message.text or "").split()
        chat_id = message.chat.id

        if len(parts) > 1 and parts[1].startswith("match_"):
            try:
                _, raw_inviter_id, test_type = parts[1].split("_", 2)
                inviter_id = int(raw_inviter_id)
                if inviter_id <= 0 or test_type not in QUESTION_BANK:
                    raise ValueError("Invalid deep link payload")

                if inviter_id == chat_id:
                    bot.send_message(
                        chat_id,
                        "😅 تو که نمی‌تونی با خودت مقایسه بشی! لینک رو باید برای یکی از دوستات بفرستی.",
                        reply_markup=get_main_menu(),
                    )
                    return

                inviter_profile = get_user_test_profile(inviter_id, test_type)
                if not inviter_profile:
                    bot.send_message(
                        chat_id,
                        "❌ متاسفانه پروفایل دوستت برای این آزمون پیدا نشد. ازش بخواه دوباره آزمون بده و لینک جدید بفرسته.",
                        reply_markup=get_main_menu(),
                    )
                    return

                user_sessions[chat_id] = {
                    "type": test_type,
                    "current_q": 0,
                    "tags": [],
                    "match_with": inviter_id,
                }
                welcome_match = (
                    f"🔗 *دوستت تو رو دعوت کرده تا تطابق «{TEST_NAMES[test_type]}» خودتون رو بسنجید!*\n"
                    "آزمون رو شروع کن تا نمودار مشترک و درصد تفاهمتون محاسبه بشه."
                )
                markup = InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🚀 شروع آزمون مقایسه", callback_data="next_q")
                )
                safe_send_message(chat_id, welcome_match, reply_markup=markup)
                return
            except Exception as exc:
                logger.warning("Invalid deep link %s: %s", parts[1], exc)

        welcome_text = (
            "به *Lumina* خوش آمدید؛ قطب‌نمای هوشمند ذهن شما. 🌌\n\n"
            "لومینا با تحلیل عمیق الگوی فکری و رفتاری شما، یک پروفایل دقیق و اختصاصی "
            "از شخصیت‌تان می‌سازد و کمک می‌کند خودتان و مسیرهای سازگار با ذهنتان را بهتر بشناسید.\n\n"
            "✨ *امکانات لومینا:*\n"
            "• ۳ آزمون تخصصی ۲۵ سوالی (معماری ذهن، تایپ شخصیتی و نقش تیمی)\n"
            "• دریافت تحلیل اختصاصی همراه با نمودار رادار واقعی و شخصی‌سازی‌شده\n"
            "• مقایسه و سنجش درصد تفاهم با دوستان و هم‌تیمی‌ها از طریق لینک دعوت\n"
            "• *کاوش بر اساس تیپ من:* جستجو در وب برای معرفی هم‌تایپ‌های تاریخی، مسیرهای شغلی، فیلم‌ها و کتاب‌های هم‌فاز\n"
            "• مشاهده تاریخچه آزمون‌ها با دستور /history\n\n"
            "برای شروع، یکی از گزینه‌های منوی زیر را انتخاب کنید:"
        )
        safe_send_message(chat_id, welcome_text, reply_markup=get_main_menu())

    @bot.message_handler(func=lambda message: message.text in BUTTON_TO_TEST)
    def select_test(message):
        chat_id = message.chat.id
        test_type = BUTTON_TO_TEST[message.text]
        user_sessions[chat_id] = {"type": test_type, "current_q": 0, "tags": []}
        markup = InlineKeyboardMarkup().add(
            InlineKeyboardButton("🚀 شروع آزمون", callback_data="next_q")
        )
        safe_send_message(chat_id, TEST_INTRO[test_type], reply_markup=markup)

    @bot.callback_query_handler(
        func=lambda call: not call.data.startswith("explore_")
    )
    def handle_quiz_callback(call):
        chat_id = call.message.chat.id
        if chat_id not in user_sessions:
            bot.answer_callback_query(
                call.id,
                "نشست شما منقضی شده. لطفاً از منو دوباره انتخاب کنید.",
                show_alert=True,
            )
            return

        bot.answer_callback_query(call.id)
        session = user_sessions[chat_id]
        test_type = session["type"]
        active_questions = QUESTION_BANK[test_type]
        total_q = len(active_questions)

        if call.data != "next_q":
            valid_tags = {tag for _, tag in active_questions[session["current_q"]]["options"]}
            if call.data not in valid_tags:
                return
            session["tags"].append(call.data)
            session["current_q"] += 1

        current_idx = session["current_q"]
        if current_idx < total_q:
            q_data = active_questions[current_idx]
            text = f"📊 {get_progress_bar(current_idx + 1, total_q)}\n\n{q_data['text']}"
            markup = InlineKeyboardMarkup(row_width=1)
            for btn_text, tag in q_data["options"]:
                markup.add(InlineKeyboardButton(btn_text, callback_data=tag))
            safe_edit_message(text, chat_id, call.message.message_id, reply_markup=markup, parse_mode=None)
            return

        safe_edit_message(
            "⏳ در حال محاسبه امتیازها، رسم نمودار و آماده‌سازی تحلیل...",
            chat_id,
            call.message.message_id,
            parse_mode=None,
        )
        bot.send_chat_action(chat_id, "upload_photo")

        user_tags = list(session["tags"])
        match_with = session.get("match_with")
        scores = calculate_scores(user_tags, test_type)

        try:
            full_name = call.from_user.first_name or "نامشخص"
            if call.from_user.username:
                full_name += f" (@{call.from_user.username})"
            save_test_result(chat_id, full_name, test_type, user_tags, scores=scores)
        except Exception:
            logger.exception("Error saving result to SQLite")

        chart_image = generate_radar_chart(scores, test_type)
        deep_link = f"https://t.me/{BOT_USERNAME}?start=match_{chat_id}_{test_type}"
        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(
            InlineKeyboardButton("🔎 کاوش هم‌تایپ، شغل، فیلم و کتاب", callback_data="explore_menu"),
            InlineKeyboardButton(
                "🔗 مقایسه با دوستم (ارسال لینک)",
                url=f"https://t.me/share/url?url={deep_link}&text=بیا%20ببینیم%20چقدر%20تفاهم%20داریم!",
            ),
        )

        try:
            ai_answer = analyze_profile(user_tags, scores, test_type)
            caption = (
                f"🔮 *تحلیل {TEST_NAMES[test_type]} شما:*\n\n"
                f"{ai_answer}\n\n"
                f"📊 *امتیازها:* {format_scores_summary(scores)}"
            )
            bot.delete_message(chat_id, call.message.message_id)
            safe_send_photo_with_text(chat_id, chart_image, caption, reply_markup=markup)

            if match_with:
                inviter_profile = get_user_test_profile(match_with, test_type)
                if inviter_profile:
                    inviter_tags, inviter_saved_scores = inviter_profile
                    inviter_scores = inviter_saved_scores or calculate_scores(inviter_tags, test_type)

                    bot.send_message(chat_id, "⏳ در حال محاسبه تفاهم و رسم نمودار مقایسه...")
                    match_text = analyze_match(inviter_tags, inviter_scores, user_tags, scores, test_type)
                    comparison_buf = generate_comparison_chart(inviter_scores, scores, test_type)

                    safe_send_photo_with_text(
                        chat_id,
                        comparison_buf,
                        f"🤝 *نتیجه مقایسه شما با میزبان:*\n\n{match_text}",
                    )
                    try:
                        comparison_buf.seek(0)
                        safe_send_photo_with_text(
                            match_with,
                            comparison_buf,
                            f"🎉 دوستت روی لینک دعوتت کلیک کرد و آزمون رو داد!\n\n🤝 *نتیجه مقایسه‌تون:*\n\n{match_text}",
                        )
                    except ApiTelegramException:
                        logger.warning("Could not deliver match result to inviter %s", match_with)
        except Exception as exc:
            logger.exception("Error finalizing quiz result")
            bot.send_message(chat_id, f"❌ خطایی رخ داد: {exc}")
        finally:
            user_sessions.pop(chat_id, None)


def main():
    global bot, BOT_USERNAME
    validate_config()
    init_db()
    bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN, threaded=BOT_THREADED)
    BOT_USERNAME = bot.get_me().username
    register_handlers()
    logger.info("Lumina bot started as @%s", BOT_USERNAME)
    bot.infinity_polling(skip_pending=True, timeout=20, long_polling_timeout=20)


if __name__ == "__main__":
    main()
