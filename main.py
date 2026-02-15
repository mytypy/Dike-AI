import logging


from langgraph.graph import StateGraph, END
from models.models import State, ExpertOpinion
from functions.functions import route_research, route_news, union_context_for_expert
from search.search import search
from agent.agents import genertae_valid_question, news_selection, parse_news, site_parser, finaly_expert


builder = StateGraph(State)

builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("parse_news", parse_news)
builder.add_node("search", search)
builder.add_node("site_parser", site_parser)
builder.add_node('expert', finaly_expert)
builder.set_entry_point('generate_question')

builder.add_edge("generate_question", "search")
builder.add_edge("generate_news_selection", "site_parser")
builder.add_edge("site_parser", "parse_news")
builder.add_edge('parse_news', 'expert')
builder.add_edge('expert', END)
builder.add_conditional_edges(
    'search',
    route_research,
    {
    'ok': 'generate_news_selection', 
    'retry': 'generate_question'
    }
)

builder.add_conditional_edges(
    'site_parser',
    route_news,
    {
        'ok': 'parse_news',
        'retry': 'generate_question'
    }
)


graph = builder.compile()
graph_png = graph.get_graph(xray=True)
png_bytes = graph_png.draw_mermaid_png()

with open("agent.png", "wb") as f:
    f.write(png_bytes)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    start_query = '''
Секс и даже мысли о нём ускоряют рост бороды — исследование.

Всё просто: когда человек испытывает возбуждение (даже мысленное), происходит скачок уровня тестостерона, который влияет на мышцы, поведение и рост волос.

При этом организму всё равно, реальный это секс или фантазия — гормональная система всё равно бустит рост волос, а на лице волосяные луковицы особенно чувствительны к тестостерону.

Эффект заметили случайно: мужчина жил в изоляции и регулярно измерял рост щетины, и каждый раз перед поездкой к женщине его борода начинала расти быстрее.

В итоге одного предвкушения было достаточно, чтобы запустить выработку гормонов.
'''
    
    final_state = graph.invoke({'start_query': start_query})
    indexing_facts = final_state['indexing_facts']
    expert: ExpertOpinion = final_state['expert_opinion']
    
    for fact_id in expert.facts_ids:
        print(indexing_facts[fact_id - 1], end='\n\n')
    
    print(f'Мнение эксперта: {final_state['expert_opinion'].response}')
    
