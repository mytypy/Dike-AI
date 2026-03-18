# import sys
# from pathlib import Path


# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.append(str(BASE_DIR))
import logging
import asyncio

from real_headers import real_headers
from langchain_community.utilities import SearxSearchWrapper
from functions.dike_requests.bot_requests import send_action_to_user
from functions.blacklist.blacklist import blacklist_filter
from models.models import State


async def search(state: State):    
    # trusted_sites = []
        
    headers = real_headers()


    wrapper = SearxSearchWrapper(searx_host='http://searxng:8080', headers=headers, k=10)
    tm_filt = state.query.time_range
    query = state.query.response
    
    search_kw = {
        "query": query,
        "categories": state.query.question_type,
        "num_results": 10
    }
    # sites = concat_sites_names(trusted_sites=trusted_sites)
    
    if tm_filt != "none":
        search_kw["time_range"] = tm_filt
    
    logging.info(f'''Ищем сайты с такими параметрами поиска:
Запрос: {query}
Категория: {state.query.question_type}
Временной промежуток: {tm_filt}
''')
    results = await asyncio.to_thread(wrapper.results, **search_kw)
    logging.info(results)

    response_len = len(results)
    
    if response_len == 0:
        logging.error(f'Вернули {response_len} сайтов ;(')
        
        return {'search_data': [], 'counter': state.counter + 1}
    else:
        logging.info('Получен ответ от мета-поисковика')
        # await send_action_to_user(message=f'Получен ответ от мета-поисковика', user_id=state.user_id)

        results = blacklist_filter(results)
        
        if len(results) == 0:
            return {'search_data': [], 'counter': state.counter + 1}
        
        return {'search_data': results, 'counter': 0}