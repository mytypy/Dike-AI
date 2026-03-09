from typing import List
from models.models import Choicer, ContentAnalysis


def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')
    
    
def get_news(choices: List[Choicer], search_news: List[dict]) -> List[dict]:
    news = []
    
    for obj in choices:
        news.append(search_news[obj.id])
        
    return news
    
    
def normalize_data_combined(summary: List[str], tones: List[str]) -> str:
    combined_data = []
    
    for index, (text, tone) in enumerate(zip(summary, tones), start=1):
        combined_data.append(f"Часть {index} (Тон: {tone}):\n{text}\n")
    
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
            f"###ИСТОЧНИК №{index}\n"
            "ССЫЛКА НА ИСТОЧНИК:\n"
            f"{news[index - 1]['link']}\n\n"
            f"Краткая выжимка:{ca_object.summary}\n"
            "Ключевые факты и утверждения:\n"
            f"{alter_join_claims}"
        )
        facts.append(for_user)
        full_context += source_block
    
    return ("###ФАКТЫ:\n" + full_context, facts)