# import sys
# from pathlib import Path


# BASE_DIR = Path(__file__).resolve().parent.parent
# sys.path.append(str(BASE_DIR))
import logging
import asyncio
import random

from real_headers import real_headers
from langchain_community.utilities import SearxSearchWrapper
# from functions.dike_requests.bot_requests import send_action_to_user
from functions.blacklist.blacklist import blacklist_filter
from functions.functions import concat_sites_names
from models.models import State
from models.settings import SearXNGSettings
from constants.constants import CORE_SITES, POOL_SITES


async def search(state: State):            
    headers = real_headers()
    settings = SearXNGSettings()

    wrapper = SearxSearchWrapper(searx_host=f'http://{settings.HOST}:{settings.PORT}', headers=headers, k=10)
    tm_filt = state.query.time_range
    query = state.query.response
    
    search_kw = {
        "query": query,
        "categories": state.query.question_type,
        "num_results": 10
    }
    standard = search_kw.copy()
    
    if tm_filt != "none":
        search_kw["time_range"] = tm_filt
    
    logging.info(f'''Ищем сайты с такими параметрами поиска:
Запрос: {query}
Категория: {state.query.question_type}
Временной промежуток: {tm_filt}
''')
    if state.query.question_type == 'news':
        other_sites = random.sample(POOL_SITES, 5)
        
        white_sites = concat_sites_names(trusted_sites=CORE_SITES + other_sites)
        search_kw['query'] = f'{query} ({white_sites})'
        search_kw['num_results'] = 15
        logging.info(f'Будем искать в белых новости списках. Параметры: {search_kw}')
        
        results = await asyncio.to_thread(wrapper.results, **search_kw)
        
        results = blacklist_filter(results)
        
        if len(results) == 0:
            logging.info('Получен ответ от мета-поисковика в белых списках')
            
            return {'search_data': results, 'counter': 0, 'is_info_from_white_list': True}
        else:
            logging.info('В белых списках пусто ;<')
    
    logging.info(f'Будем искать по всему интернету. Параметры: {standard}')
    results = await asyncio.to_thread(wrapper.results, **standard)
        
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