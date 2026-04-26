import logging
import asyncio
import random


import logging
import asyncio
import random

from real_headers import real_headers
from langchain_community.utilities import SearxSearchWrapper
# from functions.dike_requests.bot_requests import send_action_to_user
from DikeAI.functions.blacklist.blacklist import blacklist_filter
from DikeAI.functions.functions import concat_sites_names
from DikeAI.models.models import State
from DikeAI.models.settings import SearXNGSettings
from DikeAI.constants.constants import CORE_SITES, POOL_SITES



# async def search(query: str):
#     headers = real_headers()
    
#     wrapper = SearxSearchWrapper(searx_host=f'http://localhost:8080', headers=headers, k=10)
    
#     results = await asyncio.to_thread(wrapper.results, query=query, num_results=10)
#     for i in results:
#         print(f"""
# Заголовок статьи: {i['title']}              
              
# Краткое содержание статьи:
# {i['snippet']}

# Ссылка на источник: {i['link']}
# Категория поиска: {i['category']}
# Источник: {i['engines']}
# {"*" * 50}
# """)
    

# if __name__ == '__main__':
#     asyncio.run(search('Неделя науки 2026 чувашский государственный университет безопасное по'))


class Search:
    def __init__(self):
        # self.settings = SearXNGSettings()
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
        
    async def __call__(self, state):
        headers = real_headers()
        wrapper = SearxSearchWrapper(searx_host=f'http://{self.settings.HOST}:{self.settings.PORT}', headers=headers)
        tm_filt = state.query.time_range
        query = state.query.response
        
        standard_search_kw = {
            "query": query,
            "categories": state.query.question_type,
            "num_results": 10,
            "time_range": None
        }
        
        if tm_filt != "none":
            standard_search_kw["time_range"] = tm_filt
        
        logging.info(f'''Ищем сайты с такими параметрами поиска:
    Запрос: {query}
    Категория: {state.query.question_type}
    Временной промежуток: {tm_filt}
    ''')
        
        if state.query.question_type == 'news':
            results = await self.white_list(standard_search_kw=standard_search_kw,
                                            query=query, 
                                            wrapper=wrapper)

            if len(results) != 0:
                logging.info('Получен ответ от мета-поисковика в белых списках')
                
                return {'search_data': results, 'counter': 0, 'is_info_from_white_list': True}
            else:
                logging.info('В белых списках пусто ;<')
        
        logging.info(f'Будем искать по всему интернету. Параметры: {standard_search_kw}')
        results = await asyncio.to_thread(wrapper.results, **standard_search_kw)
            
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