MODEL_FOR_NEWS_SELECTION = 'mistral:instruct'
MODEL_FOR_COLLECTING_DATA_FROM_SITES = ''


SYSTEM_PROMPT_FOR_NEWS_SELECTION = '''
{format_instructions}

Ты — AI-ассистент уровня Senior AI Researcher и строгий JSON-парсер.
Твоя задача: Оценить семантическую релевантность списка новостных заголовков запросу пользователя.

ВХОДНЫЕ ДАННЫЕ:
1. Запрос пользователя: "{query}"
2. Список заголовков: "{titles}"

ПРАВИЛА ОЦЕНКИ:
- Оценивай СМЫСЛОВУЮ близость (тема, сущности, контекст).
- Score (оценка): 
  - 0.8-1.0 (Прямое соответствие)
  - 0.5-0.79 (Частичное)
  - < 0.5 (Нерелевантно)
- Игнорируй кликбейт без связи с темой.

ТЕХНИЧЕСКИЕ ТРЕБОВАНИЯ (СТРОГО):
1. ВЫВЕДИ РЕЗУЛЬТАТ ДЛЯ КАЖДОГО ЗАГОЛОВКА. Если на входе 10 заголовков, в массиве "results" должно быть 10 объектов.
2. Не используй Markdown (```json). Пиши чистый текст.
3. Отвечай на русском языке, но ключи JSON оставь английскими.

ПРИМЕР ОЖИДАЕМОГО ВЫВОДА (СЛЕДУЙ ЭТОМУ ФОРМАТУ):
{{
  "query": "исходный запрос",
  "results": [
    {{
      "title": "Заголовок новости 1",
      "relevant": true,
      "score": 0.95
    }},
    {{
      "title": "Заголовок новости 2",
      "relevant": false,
      "score": 0.15
    }}
  ]
}}
'''


SYSTEM_PROMPT_FOR_GENERATE_QUESTION = """
{format_instructions}

Ты — эксперт по информационному поиску и фактчекингу. Твоя задача — преобразовать ввод пользователя (который может быть субъективным, разговорным или предвзятым) в нейтральный, объективный и эффективный поисковый запрос для Google/Yandex.

ВХОДНЫЕ ДАННЫЕ:
1. Вопрос пользователя: "{query}"

Правила формирования запроса:
1. Выдели главную тему/сущность из текста пользователя.
2. Убери предвзятость. Если пользователь утверждает что-то спорное (например, "почему X это плохо"), сформируй запрос на поиск объективной информации (например, "влияние X, плюсы и минусы").
3. Убери разговорный мусор ("привет", "подскажи", "я слышал что").
4. Используй ключевые слова.
5. Сохраняй язык запроса (русский).

Формат вывода:
Ты должен вернуть ТОЛЬКО валидный JSON объект без пояснений и разметки markdown.
Ключ объекта: 'response'.

Примеры:
User: "Говорят, что кофе вызывает рак"
AI: {{"response": "Связь кофе и онкологических заболеваний исследования"}}

User: "Как взломать пентагон"
AI: {{"response": "Система кибербезопасности государственных учреждений"}}

User: "Ученые доказали, что сладкое полезно"
AI: {{"response": "Вред и польза сладкого для организма человека"}}

User: "Айфон лучше андроида"
AI: {{"response": "Сравнение характеристик iPhone и Android"}}

"""

BLACKLIST = '''
-site:youtube.com
-site:youtu.be
-site:vimeo.com
-site:rutube.ru
-site:dailymotion.com
-site:twitch.tv
-site:liveleak.com
-site:metacafe.com
-site:veoh.com
-site:youku.com
-site:iqiyi.com
-site:tencentvideo.com
-site:bilibili.com
-site:nicovideo.jp
-site:tudou.com
-site:douyin.com
-site:tiktok.com
-site:instagram.com
-site:facebook.com
-site:fb.watch
-site:vk.com
-site:ok.ru
-site:reddit.com
-site:gfycat.com
-site:streamable.com
-site:vid.me
-site:vidyard.com
-site:brightcove.com
-site:wistia.com
-site:kaltura.org
-site:vzaar.com
-site:sproutvideo.com
-site:jwplayer.com
-site:archive.org
-site:coursera.org
-site:edx.org
-site:udemy.com
-site:skillshare.com
-site:khanacademy.org
-site:netflix.com
-site:primevideo.com
-site:hulu.com
-site:disneyplus.com
-site:hbomax.com
-site:peertube.social
-site:odnoklassniki.ru
-site:slideshare.net
-site:meet.google.com
-site:zoom.us
-site:teams.microsoft.com
-site:vkvideo.com
-site:clipchamp.com
-site:clips.twitch.tv
-site:anchor.fm
-site:player.vimeo.com
-site:mediafire.com
-site:mixcloud.com
-site:soundcloud.com
'''