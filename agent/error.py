import asyncio
import logging
import time
import functools

from models.models import State
from agent.agent import Agent


def error_invoke_handler(func):
    
    @functools.wraps(func)
    def wrapper(state: State):
        while True:
            try:
                result = func(state)
            except Exception as er:
                logging.error(f'<{func.__name__}> Ошибка {er}... Пробуем спросить модель еще раз')
                time.sleep(1)
            else:
                return result

    return wrapper


async def ai_retryies(max_retries: int, agent: Agent, error_msg: str, final_err: str, data_for_agent: dict):
    error = None
    try:
        result = await agent.invoke(data_for_agent)
    except Exception as er:
        logging.error(f'{error_msg}. {er}')
        counter = 1
            
        while counter <= max_retries:
            try:
                logging.info(f'Попытка №{counter}...')
                await asyncio.sleep(1)
                
                result = await agent.invoke(data_for_agent)
                return result
            except Exception as er:
                counter += 1
                error = er
                logging.error(f'Ошибка парсинга (попытка {counter-1}): {er}')
            
        else:
            logging.error(f'{final_err}. {error}')
            
            raise RuntimeError(final_err)
    else:
        return result