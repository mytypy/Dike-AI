from DikeAI.models.agents_models import NewsAnalyzeItem
from DikeAI.functions.functions import normalize_data_combined, format_list


def union_context_for_expert(from_exctractor: list[NewsAnalyzeItem], news: list) -> tuple[str, list]:
    full_context = """"""
    facts = []
    
    for index, ca_object in enumerate(from_exctractor, start=1):
        analyze_obj = ca_object.analyze
        
        text_for_llm = normalize_data_combined(summary=analyze_obj.summary, tones=analyze_obj.tone,
                                               declared_sources=analyze_obj.facts.declared_sources, manipulation_markers=analyze_obj.facts.manipulation_markers,
                                               verifiable_facts=analyze_obj.facts.verifiable_facts)
        
        full_context += f'{text_for_llm}\n' if not full_context else f'\n{text_for_llm}\n'
        
        for_user = (
f"🧠 Краткая выжимка:\n{analyze_obj.summary}\n\n"
    
"📌 Ключевые факты и утверждения:\n\n"
    
f"{format_list('📎 Источники', analyze_obj.facts.declared_sources)}\n"
f"{format_list('🚩 Красные флаги', analyze_obj.facts.manipulation_markers)}\n"
f"{format_list('📊 Проверяемые факты', analyze_obj.facts.verifiable_facts)}"
)
        facts.append({"text": for_user, "link": ca_object.news['link'], "source_number": index})
    
    
    return ("###ФАКТЫ:\n" + full_context, facts)

