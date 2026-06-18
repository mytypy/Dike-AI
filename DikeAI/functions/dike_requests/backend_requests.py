import logging
from constants.constants import SETTINGS
from .api_client import request


async def set_user_new_in_db_request(user_id: int, facts: list[dict] | str, expert: str, user_question: str, verdict: str, confidence: float) -> dict[str, int] | dict:
    backend_url = SETTINGS.BACKEND_URL
    secret_header = SETTINGS.SECRET_HEADER
    
    data = {
        'user_id': user_id, 
        'facts': facts,
        'expert': expert,
        'user_question': user_question,
        'verdict': verdict,
        'confidence': confidence
    }
    
    headers = {
        'secret-header': secret_header
    }
    
    try:
        async with request.session.post(url=f'{backend_url}/api/user/set_user_new/', json=data, headers=headers) as response:
                response = await response.json()
                return response
            
    except Exception as er:
        logging.error(f'Ошибка при вставке нвоости пользователя: {er}')
        
        return {}