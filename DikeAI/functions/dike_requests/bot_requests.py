from aiohttp import ClientSession
from constants.constants import SETTINGS


async def send_action_to_user(message: str, user_id: int):
    data = {
        'message': message,
        'user_id': user_id
    }
    bot_url = SETTINGS.BOT_URL
    
    async with ClientSession() as session:
        async with session.post(url=f'{bot_url}/send_action/', json=data) as _:
            ...


async def send_response(data: dict, path: str):
    bot_url = SETTINGS.BOT_URL
    
    async with ClientSession() as session:
        async with session.post(url=f'{bot_url}/{path}/', json=data) as _:
            ...