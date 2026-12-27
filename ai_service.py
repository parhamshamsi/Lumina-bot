import json
import re
import urllib.error
import urllib.request

from config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_TIMEOUT_SECONDS,
    WEB_SEARCH_MAX_RESULTS,
    is_llm_configured,
)
from questions import EXPLORE_CONFIGS, TEST_NAMES
from scoring import format_scores_summary

CATEGORY_SEARCH_TERMS = {
    "history": "notable historical figures innovators",
    "career": "specialized modern career paths",
    "movie": "thought provoking films",
    "book": "insightful non-fiction and fiction books",
}

AXIS_LABELS_FA = {
    "Logic & Analysis": "منطق و تحلیل",
    "Creativity": "خلاقیت",
    "Teamwork": "کار تیمی",
    "Speed & Risk": "سرعت و ریسک‌پذیری",
    "Persistence": "پشتکار",
    "Extroversion": "برون‌گرایی",
    "Intuition": "شهود",
    "Logic": "منطق",
    "Flexibility": "انعطاف‌پذیری",
    "Emotion": "احساس و همدلی",
    "Leadership": "رهبری",
    "Empathy": "همدلی",
    "Execution": "اجرا",
    "Communication": "ارتباطات",
    "Conflict Mgmt": "مدیریت تعارض",
}


def _clean_output(text):
    cleaned = re.sub(r"^#{1,6}\s*", "", text or "", flags=re.MULTILINE)
    return cleaned.replace("#", "").strip()


def _call_llm(system_prompt, user_prompt, max_tokens=480, temperature=0.75):
    """Generic HTTP adapter for any chat-completions-compatible LLM endpoint.

    Replace this single function if you want to integrate a different SDK or
    request/response schema (local or cloud).
    """
    if not is_llm_configured():
        raise RuntimeError("No external LLM provider is configured.")

    endpoint = LLM_BASE_URL
    if not endpoint.endswith("/chat/completions"):
        endpoint = f"{endpoint}/chat/completions"

    payload = json.dumps(
        {
            "model": LLM_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
    ).encode("utf-8")

    headers = {"Content-Type": "application/json"}
    if LLM_API_KEY:
        headers["Authorization"] = f"Bearer {LLM_API_KEY}"

    req = urllib.request.Request(endpoint, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=LLM_TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"LLM endpoint returned HTTP {exc.code}: {detail[:200]}") from exc

    return _clean_output(data["choices"][0]["message"]["content"])


def _axis_fa(axis_name):
    return AXIS_LABELS_FA.get(axis_name, axis_name)


def build_local_profile_summary(tags, scores, test_type):
    """Deterministic Persian summary built purely from computed axis scores."""
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    top_1, top_2 = ranked[0], ranked[1]
    lowest = ranked[-1]
    selected_preview = "، ".join(tags[:4])

    if test_type == "tech":
        heading = f"ترکیب غالب: {_axis_fa(top_1[0])} و {_axis_fa(top_2[0])}"
        detail = (
            f"بر اساس پاسخ‌های ثبت‌شده، بالاترین امتیاز شما در محورهای «{_axis_fa(top_1[0])}» "
            f"({top_1[1]}/10) و «{_axis_fa(top_2[0])}» ({top_2[1]}/10) به دست آمده است. "
            f"برخی الگوهای پرتکرار انتخابی شما: {selected_preview}."
        )
        blindspot = (
            f"نقطه قابل توجه برای تقویت: محور «{_axis_fa(lowest[0])}» ({lowest[1]}/10) "
            "کمترین امتیاز را در این پروفایل داشته است."
        )
        return f"۱. {heading}\n۲. تحلیل: {detail}\n۳. باگ سیستم: {blindspot}"

    if test_type == "psycho":
        heading = f"گرایش غالب: {_axis_fa(top_1[0])} در کنار {_axis_fa(top_2[0])}"
        detail = (
            f"الگوی امتیازدهی شما نشان می‌دهد محورهای «{_axis_fa(top_1[0])}» ({top_1[1]}/10) "
            f"و «{_axis_fa(top_2[0])}» ({top_2[1]}/10) بیشترین وزن را در تصمیم‌گیری و واکنش‌های شما دارند. "
            f"نمونه ویژگی‌های انتخابی: {selected_preview}."
        )
        blindspot = (
            f"محور نیازمند تعادل: «{_axis_fa(lowest[0])}» ({lowest[1]}/10) "
            "پایین‌ترین نمره را در این آزمون ثبت کرده است."
        )
        return f"۱. تیتر: {heading}\n۲. تحلیل احساسات: {detail}\n۳. تاریک‌ترین نقطه: {blindspot}"

    heading = f"نقش غالب تیمی: تکیه بر {_axis_fa(top_1[0])} و {_axis_fa(top_2[0])}"
    detail = (
        f"در کارهای گروهی، بیشترین توانمندی ثبت‌شده شما در «{_axis_fa(top_1[0])}» ({top_1[1]}/10) "
        f"و «{_axis_fa(top_2[0])}» ({top_2[1]}/10) دیده می‌شود. "
        f"نشانه رفتاری منتخب: {selected_preview}."
    )
    blindspot = (
        f"ریسک همکاری: محور «{_axis_fa(lowest[0])}» ({lowest[1]}/10) پایین‌ترین امتیاز را گرفته است "
        "که در پروژه‌های پرفشار می‌تواند به چالش تبدیل شود."
    )
    return f"۱. نقش طلایی: {heading}\n۲. استایل تعامل: {detail}\n۳. خطر بالقوه: {blindspot}"


def compute_compatibility_percent(inviter_scores, invitee_scores):
    """Compute a deterministic compatibility percentage in [25, 99] from axis distances."""
    common_axes = [axis for axis in inviter_scores if axis in invitee_scores]
    if not common_axes:
        return 50
    max_diff = 8.0  # Scores live in [2.0, 10.0]
    avg_diff = sum(abs(inviter_scores[a] - invitee_scores[a]) for a in common_axes) / len(common_axes)
    similarity = max(0.0, 1.0 - (avg_diff / max_diff))
    return int(round(25 + similarity * 74))


def build_local_match_analysis(inviter_scores, invitee_scores, test_type):
    percent = compute_compatibility_percent(inviter_scores, invitee_scores)
    diffs = {axis: abs(inviter_scores[axis] - invitee_scores[axis]) for axis in inviter_scores if axis in invitee_scores}
    closest_axis = min(diffs, key=diffs.get)
    widest_axis = max(diffs, key=diffs.get)

    return (
        f"تحلیل تطابق در آزمون «{TEST_NAMES[test_type]}»:\n"
        f"• بیشترین هم‌راستایی: محور «{_axis_fa(closest_axis)}» "
        f"({inviter_scores[closest_axis]}/10 در برابر {invitee_scores[closest_axis]}/10)\n"
        f"• بیشترین تفاوت (فرصت مکمل بودن یا چالش): محور «{_axis_fa(widest_axis)}» "
        f"({inviter_scores[widest_axis]}/10 در برابر {invitee_scores[widest_axis]}/10)\n\n"
        f"درصد تطابق: {percent}٪"
    )


def analyze_profile(tags, scores, test_type):
    if not is_llm_configured():
        return build_local_profile_summary(tags, scores, test_type)

    tags_str = ", ".join(tags)
    scores_str = format_scores_summary(scores)

    if test_type == "tech":
        prompt = (
            f"تگ‌های کاربر: {tags_str}\n"
            f"امتیازهای محاسبه‌شده (از ۱۰): {scores_str}\n\n"
            "یک پروفایل توسعه‌دهنده و معماری ذهن شامل این ۳ بخش بنویس:\n"
            "۱. آرکی‌تایپ ذهن\n۲. تحلیل\n۳. باگ سیستم"
        )
    elif test_type == "psycho":
        prompt = (
            f"تگ‌های کاربر: {tags_str}\n"
            f"امتیازهای محاسبه‌شده (از ۱۰): {scores_str}\n\n"
            "یک پروفایل روان‌شناختی شامل این ۳ بخش بنویس:\n"
            "۱. تیتر\n۲. تحلیل احساسات\n۳. تاریک‌ترین نقطه"
        )
    else:
        prompt = (
            f"تگ‌های رفتار تیمی کاربر: {tags_str}\n"
            f"امتیازهای محاسبه‌شده (از ۱۰): {scores_str}\n\n"
            "یک پروفایل تیمی شامل این ۳ بخش بنویس:\n"
            "۱. نقش طلایی\n۲. استایل تعامل\n۳. خطر بالقوه"
        )

    return _call_llm(
        system_prompt=(
            "تو روانکاو و تحلیل‌گر صریحی هستی. از هشتگ # در تیترها استفاده نکن. "
            "تحلیل را با امتیازهای عددی داده‌شده هماهنگ بنویس، کامل ولی مختصر و حداکثر "
            "در ۱۱۰ کلمه تا جمله‌ای نیمه‌تمام نماند."
        ),
        user_prompt=prompt,
        max_tokens=480,
        temperature=0.75,
    )


def analyze_match(inviter_tags, inviter_scores, invitee_tags, invitee_scores, test_type):
    if not is_llm_configured():
        return build_local_match_analysis(inviter_scores, invitee_scores, test_type)

    prompt = (
        f"مقایسه تفاهم دو دوست بر اساس آزمون '{TEST_NAMES[test_type]}':\n"
        f"نفر اول (میزبان) — تگ‌ها: {', '.join(inviter_tags)}\n"
        f"امتیازهای نفر اول: {format_scores_summary(inviter_scores)}\n\n"
        f"نفر دوم (مهمان) — تگ‌ها: {', '.join(invitee_tags)}\n"
        f"امتیازهای نفر دوم: {format_scores_summary(invitee_scores)}\n\n"
        "یک تحلیل جذاب، دوستانه و دقیق در حد ۳ تا ۴ خط بنویس که ترکیب این دو نفر چگونه تیمی می‌سازد، "
        "نقاط قوت ترکیب آن‌ها و چالش‌های احتمالی‌شان چیست. "
        "در نهایت حتماً در یک خط مجزا بنویس: «درصد تطابق: X٪»."
    )

    return _call_llm(
        system_prompt="تو یک تحلیل‌گر رفتار و روابط تیمی هستی که با لحن صمیمی، دقیق و مستند صحبت می‌کنی.",
        user_prompt=prompt,
        max_tokens=450,
        temperature=0.75,
    )


def _load_ddgs_class():
    try:
        from duckduckgo_search import DDGS
        return DDGS
    except ImportError:
        try:
            from ddgs import DDGS
            return DDGS
        except ImportError:
            return None


def search_web(query, max_results=None):
    limit = max_results or WEB_SEARCH_MAX_RESULTS
    ddgs_cls = _load_ddgs_class()
    if ddgs_cls is None:
        return "Search unavailable: install duckduckgo-search to enable live web results."
    try:
        with ddgs_cls() as ddgs:
            results = list(ddgs.text(query, max_results=limit))
        snippets = []
        for idx, res in enumerate(results, 1):
            title = res.get("title", "").strip()
            body = res.get("body", "").strip()
            if title or body:
                snippets.append(f"{idx}. {title}: {body}")
        return "\n".join(snippets) if snippets else "No web results found."
    except Exception as exc:
        return f"Search error: {exc}"


def build_local_search_query(scores, category):
    top_axes = [axis for axis, _ in sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:2]]
    base_term = CATEGORY_SEARCH_TERMS.get(category, "personality recommendations")
    return f"{base_term} {' '.join(top_axes)}".replace("&", "and").strip()


def plan_search_query(test_type, tags, scores, category):
    if not is_llm_configured():
        return build_local_search_query(scores, category)

    config = EXPLORE_CONFIGS[category]
    raw = _call_llm(
        system_prompt=(
            "Output ONLY a short, specific, non-generic English web search query "
            f"(max 10 words, no quotes) to find {config['query_goal']}."
        ),
        user_prompt=(
            f"Test type: {test_type}\n"
            f"Scores: {format_scores_summary(scores)}\n"
            f"Traits: {', '.join(tags)}"
        ),
        max_tokens=40,
        temperature=0.7,
    )
    return raw.replace('"', "").strip()


def synthesize_web_discovery(tags, scores, web_data, category):
    if not is_llm_configured():
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:2]
        axes_fa = " و ".join(_axis_fa(axis) for axis, _ in ranked)
        return (
            f"نتایج مستقیم وب بر اساس برترین محورهای شما ({axes_fa}):\n\n"
            f"{web_data}\n\n"
            "(برای تولید جمع‌بندی تحلیلی با مدل زبانی دلخواه، می‌توانید تنظیمات اختیاری LLM را در فایل .env وارد کنید.)"
        )

    config = EXPLORE_CONFIGS[category]
    synthesis_prompt = (
        f"ویژگی‌های کاربر: {', '.join(tags)}\n"
        f"امتیازهای پروفایل (از ۱۰): {format_scores_summary(scores)}\n\n"
        f"اطلاعات استخراج‌شده از جستجوی وب:\n{web_data}\n\n"
        f"{config['synthesis_instruction']} "
        "از هشتگ # استفاده نکن و لحنت جذاب، دقیق و مستند باشد."
    )

    return _call_llm(
        system_prompt=(
            "تو تحلیل‌گر دقیق Lumina هستی که از پیشنهادهای کلیشه‌ای دوری می‌کنی "
            "و بر اساس داده‌های وب و ترکیب خاص ویژگی‌های کاربر تحلیل عمیق ارائه می‌دهی."
        ),
        user_prompt=synthesis_prompt,
        max_tokens=550,
        temperature=0.75,
    )
