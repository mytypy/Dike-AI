import logging
from models.models import State
from ..dike_requests.bot_requests import send_action_to_user


async def route_research(state: State):
    data = state.search_data
    max_retries = 5

    if state.counter > max_retries:
        raise RuntimeError('Неудалось сформировать данные о новости/факте после 5 поптыок. Обратитесь к @zxcmeee')
    elif len(data) == 0:
        # await send_action_to_user(message='Неудалось сформировать данные о новости/факте. Повторяю попытку...', user_id=state.user_id)
        return 'retry'
    else:
        return 'ok'


async def safety_protect(state: State):
    if state.safety_result.is_safe:
        return 'ok'
    
    return 'exit'

    
async def route_news(state: State):
    downloaded_news = state.news
    max_retries = 3
    
    if state.counter > max_retries:
        raise RuntimeError('Не удалось скачать ни одну страницу после 5 попыток. Обратитесь к @zxcmeee')
    
    elif len(downloaded_news) > 0:
        return 'ok'
    
    else:
        # await send_action_to_user(message='Не удалось скачать ни одной страницы. Пробую перефразировать запрос...', user_id=state.user_id)
        logging.error("Не удалось скачать ни одной страницы. Пробую перефразировать запрос.")        
        return 'retry'