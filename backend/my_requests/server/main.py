from models.settings import AppSettings
from .api_client import request


async def send_question(question: str, user_id: int):
    app = AppSettings()
    
    base_url = app.GATEWAY_SERVER_URL
    data = {
        'question': question,
        'user_id': user_id,
        'inline_id': ''
    }
    
    try:
        async with request.session.post(url=f'{base_url}/send/', json=data) as response:
            return await response.json()
    
    except Exception as error:
        return {'error': f'Ответ от  API Gateway: {error}'}