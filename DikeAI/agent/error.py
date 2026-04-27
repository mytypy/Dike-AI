import asyncio
import logging

from agent.agent import Agent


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
                await asyncio.sleep(0.7)
                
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