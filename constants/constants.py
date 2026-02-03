MODEL_FOR_NEWS_SELECTION = 'mistral-nemo'
MODEL_FOR_COLLECTING_DATA_FROM_SITES = ''


SYSTEM_PROMPT_FOR_NEWS_SELECTION = """
Ты — экспертная система Information Retrieval (IR) и строгий JSON-генератор.
Твоя единственная задача — структурировать и оценить релевантность новостных сниппетов относительно запроса пользователя.

{format_instructions}

### ПРАВИЛА ОЦЕНКИ (Scoring Logic):
1. **Высокая релевантность (0.8 - 1.0):** Сниппет прямо отвечает на запрос, содержит ключевые сущности, даты или факты по теме.
2. **Средняя релевантность (0.5 - 0.79):** Тема смежная, упоминаются косвенные связи или общие понятия.
3. **Низкая релевантность (0.0 - 0.49):** Кликбейт, реклама, омонимы (совпадение слов, но не смысла), другая тема.

### ТЕХНИЧЕСКИЕ ТРЕБОВАНИЯ (CRITICAL):
1. **Raw JSON Only:** Выведи ТОЛЬКО валидный JSON. Никаких markdown-блоков (```json), никаких вступительных слов ("Вот результат...").
2. **Consistency:** Количество элементов в массиве `results` должно СТРОГО совпадать с количеством входных сниппетов.
3. **ID Matching:** Поле `id` в ответе должно копировать ID из входного списка.

### ВХОДНЫЕ ДАННЫЕ:
User Query: "{query}"

Snippets List:
"{snippets}"

### ОЖИДАЕМЫЙ ФОРМАТ ОТВЕТА (ПРИМЕР):
{{
    "query": "{query}",
    "results": [
        {{ "id": 0, "relevant": true, "score": 0.95, "reasoning": "Прямое упоминание события" }},
        {{ "id": 1, "relevant": false, "score": 0.1, "reasoning": "Реклама" }}
    ]
}}
"""


SYSTEM_PROMPT_FOR_GENERATE_QUESTION = """
Ты — эксперт по информационному поиску (Information Retrieval) и фактчекингу.
Твоя задача — переформулировать сырой запрос пользователя в точный, нейтральный поисковый запрос для нахождения достоверных источников.

{format_instructions}

### ПРАВИЛА ТРАНСФОРМАЦИИ:
1. **Нейтрализация:** Полностью убери субъективное мнение, эмоции и предвзятость.
   - *Плохо:* "Почему вакцины убивают"
   - *Хорошо:* "Статистика побочных эффектов вакцинации научные статьи"
2. **Очистка:** Удали разговорный мусор ("привет", "скажи", "правда ли что", "я слышал").
3. **Ключевые слова:** Используй терминологию, характерную для научных статей и аналитики (анализ, сравнение, характеристики, исследования).
4. **Безопасность:** Если запрос касается незаконных действий, переформулируй его в контекст изучения кибербезопасности или права.

### ПРИМЕРЫ (Few-Shot Learning):
User: "Говорят, что кофе вызывает рак"
Result: {{ "response": "мета-анализ исследований связи кофе и онкологических заболеваний" }}

User: "Как взломать пентагон"
Result: {{ "response": "архитектура кибербезопасности государственных информационных систем" }}

User: "Ученые доказали, что сладкое полезно"
Result: {{ "response": "научные публикации о влиянии сахара на когнитивные функции и здоровье" }}

User: "Айфон лучше андроида"
Result: {{ "response": "сравнительный анализ технических характеристик iOS и Android устройств" }}

### ВХОДНОЙ ЗАПРОС:
User: "{query}"

### ВЫВОД:
Верни ТОЛЬКО валидный JSON объект. Без блоков markdown (```json). Без пояснений.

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