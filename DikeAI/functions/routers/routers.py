import logging
from models.models import State


async def safety_protect(state: State):
    return 'ok' if state.safety_result.is_safe else 'exit'

    
async def site_parser_route(state: State):
    downloaded_news = state.news
    max_retries = 2
    
    if state.counter > max_retries:
        raise RuntimeError(f'Не удалось скачать ни одну страницу после {max_retries} попыток. Обратитесь к @zxcmeee')
    
    elif len(downloaded_news) > 0:
        return 'ok'
    
    else:
        logging.error("Не удалось скачать ни одной страницы. Пробую перефразировать запрос.")        
        return 'retry'


async def news_selection_route(state: State):
    from_selectors = state.validated_titles.results
    max_retries = 4
    
    if state.counter > max_retries:
        raise RuntimeError(f'Не удалось отфильтровать ни одной новости после {max_retries} попыток. Обратитесь к @zxcmeee')
    
    if from_selectors:
        return 'ok'
    
    logging.error("Не удалось отфильтровать ни одной новости. Пробую еще раз")   
    
    return 'retry'


async def merge_search_pass(state: State):
    """Затычка для графа"""


async def merge_search_router(state: State):
    search_data = state.search_data
    tg_data = state.telegram_data
    
    max_retries = 5
    
    if state.counter > max_retries:
        raise RuntimeError(f'Неудалось сформировать данные о новости/факте после {max_retries} поптыок. Обратитесь к @zxcmeee')
        
    elif len(search_data) == 0 and len(tg_data) == 0:
        return 'retry'
    else:
        return 'ok'