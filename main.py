import logging


from langgraph.graph import StateGraph, END
from models.models import State
from functions.functions import route_research, route_news, union_context_for_expert
from search.search import search
from agent.agents import genertae_valid_question, news_selection, parse_news, site_parser


builder = StateGraph(State)
builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("parse_news", parse_news)
builder.add_node("search", search)
builder.add_node("site_parser", site_parser)
builder.set_entry_point('generate_question')

builder.add_edge("generate_question", "search")
builder.add_edge("generate_news_selection", "site_parser")
builder.add_edge("site_parser", "parse_news")
builder.add_edge('parse_news', END)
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
Женатые люди зарабатывают на 75% больше холостых — исследование

Их профессиональная эффективность выше, как и вероятность карьерного роста. Причина кроется в эффекте «добросовестного партнера»: стабильные и поддерживающие отношения формируют среду, в которой человек может полностью реализовать себя и достичь большей продуктивности.

'''
    
    final_state = graph.invoke({'start_query': start_query})
    print(union_context_for_expert(from_exctractor=final_state['from_exctractor']))
    