import logging
from typing import List


from langgraph.graph import StateGraph, END
from models.models import ContentAnalysis, Claim, State, ContentAnalysis
from functions.functions import route_research, route_news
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
        'retry': 'site_parser'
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
Безделье реально спасает психику — говорят учёные. 

Только в моменты полного «ничегонеделанья» мозг по-настоящему отдыхает, организм расслабляется и даже запускает восстановление ДНК

'''
    
    final_state = graph.invoke({'start_query': start_query})
    
    for index, ca_object in enumerate(final_state['from_exctractor'], start=1):
        ca_object: ContentAnalysis = ca_object
        keys_claims: List[Claim] = ca_object.key_claims
        keys_str = ' '.join([f'Четкое утверждение: {i.statement}\nТочная цитата из текста: {i.quote}\nТип удтверждения: {i.claim_type}\nНасколько уверенно автор заявляет это: {i.confidence}%\n' for i in keys_claims])
        
        logging.info(f"""
Сайт №{index}:
Краткая выжимка: {ca_object.summary}
Общий тон статьи: {ca_object.tone}

{keys_str}
\n\n
""")