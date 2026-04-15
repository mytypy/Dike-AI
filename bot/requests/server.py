from aiohttp import ClientSession, ClientTimeout
from settings.settings import AppSettings


async def send_question(question: str, user_id: int):
    app = AppSettings()
    
    base_url = app.SERVER_URL
    data = {
        'question': question,
        'user_id': user_id,
        'from_out': 'bot'
    }
    
    try:
        async with ClientSession(timeout=ClientTimeout(total=1000)) as session:
            async with session.post(url=f'{base_url}/send/', json=data) as response:
                return await response.json()
    
    except Exception:
        return {'error': 'В данный момент система DikeAI не работает. Приносим свои извинения :('}