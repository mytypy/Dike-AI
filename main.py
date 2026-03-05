import logging
import time
import warnings
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.validation import SendData

from langgraph.graph import StateGraph, END
from models.models import State, ExpertOpinion
from functions.functions import route_research, route_news
from search.search import search
from agent.agents import genertae_valid_question, news_selection, parse_news, site_parser, finaly_expert


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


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
app = FastAPI()


@app.post('/send/')
async def run_agents(data: SendData):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    start = time.time()
    try:
        final_state = await graph.ainvoke({'start_query': data.question, 'user_id': data.user_id})
    except Exception as er:
        end = time.time()
        time_response = end - start
        logging.info(er)
        
        return JSONResponse({'error': f'{er}', 'dev': f'{er}', 'time_response': time_response}, status_code=500)
    else:
        indexing_facts = final_state['indexing_facts']
        expert: ExpertOpinion = final_state['expert_opinion']
        end = time.time()
        time_response = end - start
        
        return JSONResponse({'facts': indexing_facts, 'expert': expert.response, 'fact_ids': expert.facts_ids, 'time_response': time_response}, status_code=200)


# graph_png = graph.get_graph(xray=True)
# png_bytes = graph_png.draw_mermaid_png()

# with open("agent.png", "wb") as f:
#     f.write(png_bytes)


# if __name__ == '__main__':
#     logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
#     start_query = '''
# Путин умер?
# '''
#     final_state = asyncio.run(graph.ainvoke({'start_query': start_query}))
#     try:
#         ...
#     except Exception as er:
#         logging.info(er)
#     else:
#         indexing_facts = final_state['indexing_facts']
#         expert: ExpertOpinion = final_state['expert_opinion']
        
#         for fact_id in expert.facts_ids:
#             print(indexing_facts[fact_id - 1], end='\n\n')
            
#         print(f'Мнение эксперта: {final_state['expert_opinion'].response}')