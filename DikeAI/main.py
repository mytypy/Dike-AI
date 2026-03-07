import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from models.settings import RabbitMqSettings
from rabbitmq.settings import get_connection
from rabbitmq.consumer import consume_messages


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    
    settings = RabbitMqSettings()
    logging.info('Consumer подключается')
    app.state.connection = await get_connection(host='rabbitmq', port=5672, login=settings.DEFAULT_USER, password=settings.DEFAULT_PASS)
    app.state.channel = await app.state.connection.channel()
    
    await consume_messages(channel=app.state.channel, queue_name=settings.QUEUE)
    
    yield

    
app = FastAPI(lifespan=lifespan)


# @app.post('/send/')
# async def run_agents(data: SendData):
#     start = time.time()
#     try:
#         final_state = await graph.ainvoke({'start_query': data.question, 'user_id': data.user_id})
#     except Exception as er:
#         end = time.time()
#         time_response = end - start
#         logging.info(er)
        
#         return JSONResponse({'error': f'{er}', 'dev': f'{er}', 'time_response': time_response}, status_code=500)
#     else:
#         indexing_facts = final_state['indexing_facts']
#         expert: ExpertOpinion = final_state['expert_opinion']
#         end = time.time()
#         time_response = end - start
        
#         return JSONResponse({'facts': indexing_facts, 'expert': expert.response, 'fact_ids': expert.facts_ids, 'time_response': time_response}, status_code=200)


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