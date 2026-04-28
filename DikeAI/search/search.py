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


class Search:
    def __init__(self):
        self.settings = SearXNGSettings()
        pass
    
    async def white_list(self, standard_search_kw: dict, query: str, wrapper: SearxSearchWrapper):
        extended_search_kw = {
            **standard_search_kw
        }
            
        other_sites = random.sample(POOL_SITES, 5)
        core_sites = random.sample(CORE_SITES, 5)
            
        white_sites = concat_sites_names(trusted_sites=other_sites + core_sites)
        extended_search_kw['query'] = f'{query} ({white_sites})'
        extended_search_kw['num_results'] = 15
            
        logging.info(f'Будем искать в белых новости списках. Параметры: {extended_search_kw}')
            
        results = await asyncio.to_thread(wrapper.results, **extended_search_kw)
        
        return results
        
    async def __call__(self, state: State):
        headers = real_headers()
        wrapper = SearxSearchWrapper(searx_host=f'http://{self.settings.HOST}:{self.settings.PORT}', headers=headers)
        tm_filt = state.agent.query.time_range
        query = state.agent.query.response
        
        standard_search_kw = {
            "query": query,
            "categories": state.agent.query.question_type,
            "num_results": 10,
            "time_range": None
        }
        
        if tm_filt != "none":
            standard_search_kw["time_range"] = tm_filt
        
        logging.info(f'''Ищем сайты с такими параметрами поиска:
    Запрос: {query}
    Категория: {state.agent.query.question_type}
    Временной промежуток: {tm_filt}
    ''')
        
        if state.agent.query.question_type == 'news':
            results = await self.white_list(standard_search_kw=standard_search_kw,
                                            query=query, 
                                            wrapper=wrapper)

            if len(results) != 0:
                logging.info('Получен ответ от мета-поисковика в белых списках')
                
                return {'search': {'search_data': results, 'is_white_list': True}, 'meta':{'counter': 0}}
            else:
                logging.info('В белых списках пусто ;<')
        
        logging.info(f'Будем искать по всему интернету. Параметры: {standard_search_kw}')
        results = await asyncio.to_thread(wrapper.results, **standard_search_kw)
            
        logging.info(results)

        response_len = len(results)
            
        if response_len == 0:
            logging.error(f'Вернули {response_len} сайтов ;(')
            
            return {'search': {'search_data': []}, 'meta': {'counter': state.meta.counter + 1}}
        else:
            logging.info('Получен ответ от мета-поисковика')
            # await send_action_to_user(message=f'Получен ответ от мета-поисковика', user_id=state.user_id)

            results = blacklist_filter(results)
            
            if len(results) == 0:
                return {'search': {'search_data': []}, 'meta': {'counter': state.meta.counter + 1}}
            
            return {'search': {'search_data': results}, 'meta': {'counter': 0}}