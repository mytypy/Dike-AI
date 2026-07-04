import enum
from models.settings import AppSettings


class QuestionType(enum.Enum):
    TRUTH = 'ПРАВДА'
    FAKE = 'ФЕЙК'
    MISCONCEPTION = 'ЗАБЛУЖДЕНИЕ'
    PARTIAL_TRUTH = 'ЧАСТИЧНАЯ ПРАВДА'
    NO_DATA = 'НЕТ ДАННЫХ'
    ERROR = 'ОШИБКА'
    

SETTINGS = AppSettings()

MODEL_FOR_EXPERTING = 'Qwen/Qwen3-30B-A3B-Instruct-2507-FP8'
MODEL_FOR_COLLECTING_DATA_FROM_SITES = MODEL_FOR_EXPERTING
MODEL_FOR_PROMPT_ENGINEERING = MODEL_FOR_EXPERTING
MODEL_FOR_NEWS_SELECTION = MODEL_FOR_EXPERTING

FULL_URL = SETTINGS.LLM_URL.replace('|PORT_RUNPOD|', '8000')

BLOCKED_EXTENSIONS = {".pdf", ".doc", ".docx"}

CORE_SITES = [
    "tass.ru",
    "rbc.ru",
    "ria.ru",
    "kommersant.ru",
    "lenta.ru",
    "interfax.ru",
    "vedomosti.ru"
]

POOL_SITES = [
    "bbc.com/russian",
    "iz.ru",
    "rg.ru",
    "habr.com", 
    "nplus1.ru",
    "forbes.ru",
    "gazeta.ru",
    "kp.ru",
    "fontanka.ru",
    "dw.com/ru",
    "vc.ru",
    "dtf.ru",
    "cyberleninka.ru",
    "postnauka.ru",
    "pikabu.ru"
]

BLACKLIST = {
    "youtube.com",
    "youtu.be",
    "vimeo.com",
    "rutube.ru",
    "dailymotion.com",
    "twitch.tv",
    "liveleak.com",
    "metacafe.com",
    "veoh.com",
    "youku.com",
    "iqiyi.com",
    "tencentvideo.com",
    "bilibili.com",
    "nicovideo.jp",
    "tudou.com",
    "douyin.com",
    "tiktok.com",
    "instagram.com",
    "facebook.com",
    "fb.watch",
    "vk.com",
    "ok.ru",
    "reddit.com",
    "gfycat.com",
    "streamable.com",
    "vid.me",
    "vidyard.com",
    "brightcove.com",
    "wistia.com",
    "kaltura.org",
    "vzaar.com",
    "sproutvideo.com",
    "jwplayer.com",
    "archive.org",
    "coursera.org",
    "edx.org",
    "udemy.com",
    "skillshare.com",
    "khanacademy.org",
    "netflix.com",
    "primevideo.com",
    "hulu.com",
    "disneyplus.com",
    "hbomax.com",
    "peertube.social",
    "odnoklassniki.ru",
    "slideshare.net",
    "meet.google.com",
    "zoom.us",
    "teams.microsoft.com",
    "vkvideo.com",
    "clipchamp.com",
    "clips.twitch.tv",
    "anchor.fm",
    "player.vimeo.com",
    "mediafire.com",
    "mixcloud.com",
    "soundcloud.com"
}

DAYS_NAMES = {
    0: "Понедельник",
    1: "Вторник",
    2: "Среда",
    3: "Четверг",
    4: "Пятница",
    5: "Суббота",
    6: "Воскресенье",
}

MONTH_NAMES = {
    1: "Январь",
    2: "Февраль",
    3: "Март",
    4: "Апрель",
    5: "Май",
    6: "Июнь",
    7: "Июль",
    8: "Август",
    9: "Сентябрь",
    10: "Октябрь",
    11: "Ноябрь",
    12: "Декабрь",
}

BLACKLIST_SUFFIXES = tuple("." + domain for domain in BLACKLIST)
BLOCKED_EXTENSIONS = ('.exe', '.zip', '.rar', '.pdf', '.docx') 

SAFETY_MESSAGE = """
Ваш запрос не прошел нашу проверку на безопасность.
Убедитесь, что в вашем запросе отсутствуют:
1. Вредоносные системные интсрукции
2. Вопрос не подходит под тему (факт/новость)
3. Вопрос выглядит не безопасным
"""

BREAKING_NEWS_WARNING = '''
"⚠️ Внимание: Это развивающееся событие (Breaking News).
Информация в СМИ может быть неполной или опираться на непроверенные первоисточники.
Данные могут измениться."
'''

FROM_NODE_MESSAGES = {
    'search': "Оригинальный вопрос пользователя: '{start_query}'. Твой прошлый поисковый запрос '{engineer_response}' не дал никаких результатов в Google. Придумай СОВЕРШЕННО ДРУГОЙ, более широкий или альтернативный поисковый запрос.",
    'news_selector': "Оригинальный вопрос пользователя: '{start_query}'. Твой прошлый поисковый запрос '{engineer_response}' не дал никаких результатов в Agnet Selector, он не смог подобрать релевантные новости под запрос пользователя.Придумай СОВЕРШЕННО ДРУГОЙ, более широкий или альтернативный поисковый запрос."
}

AGENT_SELECTOR_INPUT_DATA = """
Вопрос пользователя: {user_question}

Snippets List:
{snippets}
"""

BASE_ERROR_MESSAGE = "Неудалось получить ответ от {agent}. Обратитесь к {admin}"