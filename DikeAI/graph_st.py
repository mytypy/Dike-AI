from langgraph.graph import StateGraph, END
from models.models import State
from functions.routers.routers import route_research, route_news, safety_protect
from search.search import search
from agent.agents import genertae_valid_question, news_selection, parse_news, site_parser, finaly_expert, safety_filter


builder = StateGraph(State)

builder.add_node("safety_filter", safety_filter)
builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("parse_news", parse_news)
builder.add_node("search", search)
builder.add_node("site_parser", site_parser)
builder.add_node('expert', finaly_expert)
builder.set_entry_point('safety_filter')

# builder.add_edge('safety_filter', 'generate_question')
builder.add_edge("generate_question", "search")
builder.add_edge("generate_news_selection", "site_parser")
builder.add_edge("site_parser", "parse_news")
builder.add_edge('parse_news', 'expert')
builder.add_edge('expert', END)
builder.add_conditional_edges(
    'safety_filter',
    safety_protect,
    {
        'ok': 'generate_question',
        'exit': END
    }
)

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
# graph_png = graph.get_graph(xray=True)
# png_bytes = graph_png.draw_mermaid_png()

# with open("agent.png", "wb") as f:
#     f.write(png_bytes)