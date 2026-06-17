import logging
from typing import List
from models.agents_models import NewsAnalyzeItem


def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')
    
    
def get_news(choices: list, search_news: List[dict]) -> List[dict]:
    news = []
    
    for obj in choices:
        news.append(search_news[obj.id])
        
    return news
    

def format_list(title: str, items: list[str]) -> str:
    formatted = "\n".join(f"• {item}" for item in items)
    
    return f"{title}:\n{formatted}\n"


def normalize_data_combined(summary: list[str], tones: list[str],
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


def union_context_for_expert(from_exctractor: list[NewsAnalyzeItem]) -> tuple[str, list]:
    full_context = """"""
    facts = []
    
    for index, ca_object in enumerate(from_exctractor, start=1):
        news = ca_object.news
        analyze_obj = ca_object.analyze
        
        text_for_llm = normalize_data_combined(summary=[analyze_obj.summary], tones=[analyze_obj.tone],
                                               declared_sources=[analyze_obj.facts.declared_sources], manipulation_markers=[analyze_obj.facts.manipulation_markers],
                                               verifiable_facts=[analyze_obj.facts.verifiable_facts])
        
        full_context += f'{text_for_llm}\n' if not full_context else f'\n{text_for_llm}\n'
        
        for_user = (
f"🧠 Краткая выжимка:\n{analyze_obj.summary}\n\n"
    
"📌 Ключевые факты и утверждения:\n\n"
    
f"{format_list('📎 Источники', analyze_obj.facts.declared_sources)}\n"
f"{format_list('🚩 Красные флаги', analyze_obj.facts.manipulation_markers)}\n"
f"{format_list('📊 Проверяемые факты', analyze_obj.facts.verifiable_facts)}"
)
        facts.append({"text": for_user, "link": news['link'], "source_number": index})
    
    
    return ("###ФАКТЫ:\n" + full_context, facts)