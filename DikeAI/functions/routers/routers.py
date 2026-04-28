import logging
from models.models import State


async def route_research(state: State):
    data = state.search.search_data
    max_retries = 5

    if state.meta.counter > max_retries:
        raise RuntimeError(f'Неудалось сформировать данные о новости/факте после {max_retries} поптыок. Обратитесь к @zxcmeee')
    
    elif len(data) == 0:
        return 'retry'
    else:
        return 'ok'


async def safety_protect(state: State):
    return 'ok' if state.agent.safety_result.is_safe else 'exit'

    
async def site_parser_route(state: State):
    downloaded_news = state.agent.news
    max_retries = 2
    
    if state.meta.counter > max_retries:
        raise RuntimeError(f'Не удалось скачать ни одну страницу после {max_retries} попыток. Обратитесь к @zxcmeee')
    
    elif len(downloaded_news) > 0:
        return 'ok'
    
    else:
        logging.error("Не удалось скачать ни одной страницы. Пробую перефразировать запрос.")        
        return 'retry'


async def news_selection_route(state: State):
    from_selectors = state.agent.validated_titles.results
    max_retries = 5
    
    if state.meta.counter > max_retries:
        raise RuntimeError(f'Не удалось отфильтровать ни одной новости после {max_retries} попыток. Обратитесь к @zxcmeee')
    
    if from_selectors:
        return 'ok'
    
    logging.error("Не удалось отфильтровать ни одной новости. Пробую еще раз")   
    
    return 'retry'