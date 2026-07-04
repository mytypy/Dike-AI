from langgraph.graph import StateGraph, END
from models.models import State
from functions.routers.routers import site_parser_route, safety_protect, news_selection_route, merge_search_pass, merge_search_router
from search.search import Search
from agent.agents import agent_prompt_engineer, agent_news_selector, agent_news_parser, site_parser, agent_expert, agent_moderator
from vectorsearch.vector import request_to_telethon_client


search = Search()
builder = StateGraph(State)

builder.add_node("agent_moderator", agent_moderator)
builder.add_node("agent_prompt_engineer", agent_prompt_engineer)
builder.add_node("agent_news_selection", agent_news_selector)
builder.add_node("agent_news_parser", agent_news_parser)
builder.add_node("search", search)
builder.add_node("site_parser", site_parser)
builder.add_node("agent_expert", agent_expert)
builder.add_node("vector_search", request_to_telethon_client)
builder.add_node("merge_search_pass", merge_search_pass)


builder.set_entry_point('agent_moderator')


builder.add_conditional_edges(
    'agent_moderator',
    safety_protect,
    {
        'ok': 'agent_prompt_engineer',
        'exit': END
    }
)
builder.add_edge("agent_prompt_engineer", "search")
builder.add_edge("agent_prompt_engineer", "vector_search")

builder.add_edge("search", "merge_search_pass")
builder.add_edge("vector_search", "merge_search_pass")

builder.add_conditional_edges( # Если поиск не дал результатов, то идем в агента-инженера и даем ему текст, который говорит, что поиск не дал результатов
    'merge_search_pass',
    merge_search_router,
    {
    'ok': 'agent_news_selection', 
    'retry': 'agent_prompt_engineer'
    }
)

builder.add_conditional_edges( # Если селектор не дал релевантных новостей, то мы идем в инженера и явно об этом указываем
    'agent_news_selection',
    news_selection_route,
    {
        'ok': 'site_parser',
        'retry': 'agent_prompt_engineer'
    }
)

builder.add_conditional_edges( # Если не удалось спарсить страницу, то идем в нашу ноду и делаем запросы с Drission Page
    'site_parser',
    site_parser_route,
    {
        'ok': 'agent_news_parser',
        'retry': 'site_parser'
    }
)

builder.add_edge('agent_news_parser', 'agent_expert')

graph = builder.compile()
graph_png = graph.get_graph(xray=True)
png_bytes = graph_png.draw_mermaid_png()


with open("agent.png", "wb") as f:
    f.write(png_bytes)