# import sys
# from pathlib import Path


# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.append(str(BASE_DIR))
import logging
import asyncio

from langchain_community.utilities import SearxSearchWrapper
from functions.functions import blacklist_filter, send_action_to_user
from models.models import State


async def search(state: State):    
    # trusted_sites = []
        
    headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)",
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
    }

    wrapper = SearxSearchWrapper(searx_host='http://searxng:8080', headers=headers, k=10)
    # sites = concat_sites_names(trusted_sites=trusted_sites)
    
    query = state.query.response
    results = await asyncio.to_thread(wrapper.results, query=query, categories='general', num_results=10)
    logging.info(results)

    response_len = len(results)
    
    if response_len == 0:
        logging.error(f'Вернули {response_len} сайтов ;(')
        
        return {'search_data': [], 'counter': state.counter + 1}
    else:
        logging.info('Получен ответ от мета-поисковика')
        await send_action_to_user(message=f'Получен ответ от мета-поисковика', user_id=state.user_id)

        results = blacklist_filter(results)
        
        if len(results) == 0:
            return {'search_data': [], 'counter': state.counter + 1}
        
        return {'search_data': results, 'counter': 0}