from typing import List
from models.agents_models import ContentAnalysis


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


def normalize_data_combined(summary: List[str], tones: List[str],
                            declared_sources: List[str], manipulation_markers: List[str],
                            verifiable_facts: List[str]) -> str:
    combined_data = []
    
    for index, (text, tone, sources, markers, facts) in enumerate(zip(summary, tones,
                                             declared_sources, manipulation_markers,
                                             verifiable_facts), start=1):
        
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


def union_context_for_expert(from_exctractor: List[ContentAnalysis], news: list) -> tuple[str, list]:
    full_context = """"""
    facts = []
    
    for index, ca_object in enumerate(from_exctractor, start=1):
        claims_list = []
        
        for claim in ca_object.key_claims:
            claim_str = (
                f"  - [{claim.claim_type}] {claim.statement}\n"
                f"    Цитата: \"{claim.quote}\" (Уверенность: {claim.confidence}%)"
            )
            claims_list.append(claim_str)
        
        alter_join_claims = "".join(claims_list[:10])
        claims_text = "".join(claims_list)
        
        source_block = (
            f"### ИСТОЧНИК №{index}\n"
            f"**SUMMARY.Краткая выжимка:** {ca_object.summary}\n"
            f"**TONE.Тон:** {ca_object.tone}\n"
            "**KEY_CLAIMS.Ключевые факты и утверждения:**\n"
            f"{claims_text}\n"
            f"{'-'*40}\n\n"
        )
        for_user = (
            f"Краткая выжимка:{ca_object.summary}\n"
            "Ключевые факты и утверждения:\n"
            f"{alter_join_claims}"
        )
        facts.append({"text": for_user, "link": news[index - 1]['link'], "source_number": index})
        full_context += source_block
    
    return ("###ФАКТЫ:\n" + full_context, facts)