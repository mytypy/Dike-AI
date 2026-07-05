import logging


from models.models import State
from models.agents_models import TelegramData
from functions.dike_requests.api_client import request
from models.settings import AppSettings


async def request_to_telethon_client(state: State):
    settings = AppSettings()
    
    headers = {
        'PASSWORD': settings.TELETHON_SECRET
    }
    
    logging.info('Ищем информацию в Telegram...')
    try:
        async with request.session.get(f'{settings.TELETHON_URL}/news/{state.query.response}/', headers=headers) as resp:
            response = await resp.json()
            telegram_data = [
                TelegramData.model_validate(item)
                for item in response
            ]
            
    except Exception as er:
        logging.error(f'Неудалось получить ответ от телеграм-клиента. Ошибка: {er}')
        
        return {'telegram_data': []}
    
    logging.info(f'Получили {len(telegram_data)} новости из Telegram')
    
    return {'telegram_data': telegram_data}