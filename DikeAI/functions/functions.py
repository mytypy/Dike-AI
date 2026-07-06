from typing import List
from datetime import datetime
from zoneinfo import ZoneInfo

from models.agents_models import NewsAnalyzeItem, SearchData, TelegramData, Choicer
from constants.constants import DAYS_NAMES, MONTH_NAMES


def date_transform(date: datetime) -> str:
    day_name = DAYS_NAMES[date.weekday()]
    month_name = MONTH_NAMES[date.month]
    msk_time = datetime.now(ZoneInfo("Europe/Moscow"))

    time_in_moscow = msk_time.strftime("%H:%M")
    
    return f'Месяц: {month_name}. День недели: {day_name}. Номер дня: {date.day}. Время по Москве: {time_in_moscow}'
    
    
def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[SearchData]):
    return "\n".join(f"{index}. {value.snippet.title()}" for index, value in enumerate(data)).replace('...', '')
    
    
def get_news(choices: List[Choicer], search_news: List[SearchData]) -> List[dict]:
    news = []
    
    for obj in choices:
        news.append(search_news[obj.id])
        
    return news
    

def format_list(title: str, items: list[str]) -> str:
    formatted = "\n".join(f"• {item}" for item in items)
    
    return f"{title}:\n{formatted}\n"


def days_ago_back(now: datetime, date: datetime):
    to_msc_now = now.astimezone(ZoneInfo("Europe/Moscow"))
    to_msc_tg = date.astimezone(ZoneInfo("Europe/Moscow"))
    
    return to_msc_now - to_msc_tg
    

def normalize_data_for_chunker(summary: list[str], tones: list[str],
                            declared_sources: list[str], manipulation_markers: list[str],
                            verifiable_facts: list[str]) -> str:
    combined_data = []
    
    
    for index, (text, tone, sources, markers, facts) in enumerate(zip(summary, tones,
                                             declared_sources, manipulation_markers,
                                             verifiable_facts, strict=True), start=1):
        
        combined_data.append(f"""
Часть {index}
Тон: {tone}

Источники:
- {"\n- ".join(sources)}

Красные флаги:
- {"\n- ".join(markers)}

Сухие факты:
- {"\n- ".join(facts)}

Краткая выжимка:
{text}

""")

    return "\n".join(combined_data)


def normalize_data_combined(main_index: int, 
                            summary: str, tone: str,
                            declared_sources: list[str], manipulation_markers: list[str],
                            verifiable_facts: list[str]) -> str:
    
    declared_sources = declared_sources[:]
    manipulation_markers = manipulation_markers[:]
    verifiable_facts = verifiable_facts[:]
    
    for index in range(len(declared_sources)):
        if (index == 0 or index != 0) and index != len(declared_sources) - 1:
            declared_sources[index] = f'{15 * ' '}- {declared_sources[index]}\n'
        elif index == len(declared_sources) - 1:
            declared_sources[index] = f'{15 * ' '}- {declared_sources[index]}'
            
    for index in range(len(manipulation_markers)):
        if (index == 0 or index != 0) and index != len(manipulation_markers) - 1:
            manipulation_markers[index] = f'{15 * ' '}- {manipulation_markers[index]}\n'
        elif index == len(manipulation_markers) - 1:
            manipulation_markers[index] = f'{15 * ' '}- {manipulation_markers[index]}'

    for index in range(len(verifiable_facts)):
        if (index == 0 or index != 0) and index != len(verifiable_facts) - 1:
            verifiable_facts[index] = f'{15 * ' '}- {verifiable_facts[index]}\n'
        elif index == len(verifiable_facts) - 1:
            verifiable_facts[index] = f'{15 * ' '}- {verifiable_facts[index]}'
    
    return f"""
    <source index="{main_index}" type="web_news">
        <metadata>
            <tone>{tone}</tone>
        </metadata>
        <content>
            <summary>{summary}</summary>
            <declared_sources>
{"".join(declared_sources)}
            </declared_sources>
            <manipulation_markers>
{"".join(manipulation_markers)}
            </manipulation_markers>
            <verifiable_facts>
{"".join(verifiable_facts)}
            </verifiable_facts>
        </content>
    </source>
"""


def union_context_for_expert(from_exctractor: list[NewsAnalyzeItem], telegram_data: list[TelegramData]) -> tuple[str, list]:
    full_context = """
<sources>
"""
    facts = []
    
    for index, ca_object in enumerate(from_exctractor, start=1):
        news = ca_object.news
        analyze_obj = ca_object.analyze
        
        text_for_llm = normalize_data_combined(main_index=index, summary=analyze_obj.summary, tone=analyze_obj.tone,
                                               declared_sources=analyze_obj.facts.declared_sources, manipulation_markers=analyze_obj.facts.manipulation_markers,
                                               verifiable_facts=analyze_obj.facts.verifiable_facts)
        
        full_context += text_for_llm
        
        for_user = (
f"🧠 Краткая выжимка:\n{analyze_obj.summary}\n\n"
    
"📌 Ключевые факты и утверждения:\n\n"
    
f"{format_list('📎 Источники', analyze_obj.facts.declared_sources)}\n"
f"{format_list('🚩 Красные флаги', analyze_obj.facts.manipulation_markers)}\n"
f"{format_list('📊 Проверяемые факты', analyze_obj.facts.verifiable_facts)}"
)
        facts.append({"text": for_user, "link": news.link, "source_number": index})
    
    index += 1
    for obj in telegram_data:
        data: TelegramData = obj
        date = date_transform(date=data.date)
        date_now = datetime.now()
        days_ago = days_ago_back(now=date_now, date=data.date)
        
        text_for_llm_tg = union_telegram_data(index, channel=data.channel, date=date, text=data.news, days_ago=days_ago)
        full_context += text_for_llm_tg
        
        for_user_tg = f"""
━━━━━━━━━━━━━━━━━━━━
📰 НОВОСТЬ
━━━━━━━━━━━━━━━━━━━━

{data.news}

📢 Источник: {data.link}
🗓️ Опубликовано: {date}
━━━━━━━━━━━━━━━━━━━━     
"""     
        facts.append({"text": for_user_tg, "channel": data.channel, 'link': data.link, "source_number": index})
        index += 1
        
    full_context += "</sources>"
    
    return ("###ИСТОЧНИКИ:" + full_context, facts)


def union_telegram_data(index: int, channel: str, date: str, text: str, days_ago: int) -> str:
    return f"""
    <source index="{index}" type="telegram">
        <metadata>
            <channel>{channel}</channel>
            <date>{date}</date>
            <days_ago>{days_ago}</days_ago>
        </metadata>
        <content>
            {text}
        </content>
    </source>
"""
