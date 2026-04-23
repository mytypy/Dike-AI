from aiohttp import ClientSession
from models.settings import AppSettings


async def send_question(question: str, user_id: int):
    app = AppSettings()
    
    base_url = app.GATEWAY_SERVER_URL
    data = {
        'question': question,
        'user_id': user_id,
        'inline_id': ''
    }
    
    try:
        async with ClientSession() as session:
            async with session.post(url=f'{base_url}/send/', json=data) as response:
                return await response.json()
    
    except Exception:
        return {'error': 'API Gateway не отвечает :('}