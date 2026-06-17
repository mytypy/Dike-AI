from constants.constants import SETTINGS
from .api_client import request


async def send_action_to_user(message: str, inline_id: str):
    data = {
        'message': message,
        'inline_id': inline_id
    }
    bot_url = SETTINGS.BOT_URL
    
    async with request.session.post(url=f'{bot_url}/send_action/', json=data) as _:
        pass


async def send_response(data: dict, path: str):
    bot_url = SETTINGS.BOT_URL
    
    async with request.session.post(url=f'{bot_url}/{path}/', json=data) as _:
        pass