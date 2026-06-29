import asyncio
import logging
from my_request.request_client import request
from models.settings import RunpodSettings
    

class Infinity:
    
    def __init__(self):
        settings = RunpodSettings()
        
        self.headers = {
            'PASSWORD': settings.PASSWORD
        }
        self.url = settings.URL
    
    async def create_embeddings(self, query: list[str]) -> tuple[float, dict[str, int|float]]:
        data = {
            'query': query
        }
        
        try:
            async with request.session.post(url=f'{self.url}/embeddings/', json=data, headers=self.headers) as resp:
                response: dict = await resp.json()
                        
        except Exception as er:
            logging.error(f'Неудалось получить ответ от embeddings. Ошибка: {er}')
            return None, None
        
        else:
            error = response.get('error')
            
            if error:
                logging.error(f'Получили ошибку от embeddings. Error: {error}')
                
                return None, None
            elif not isinstance(response, dict):
                logging.error(f'Embeddings вернул что-то странное: {response}')
                
                return None, None
            
        dense = response['dense']        
        data_to_sparse = response['data_to_sparse']
            
        return dense, data_to_sparse
    
    async def compute_score_from_reranker(self, query: str, news: list[str]) -> list[dict[str, int|float|str]]:
        data = {
            'query': query,
            'condidates': news
        }
        
        try:
            async with request.session.post(url=f'{self.url}/rerank/', json=data, headers=self.headers) as resp:
                response: dict = await resp.json()
                
        except Exception as er:
            logging.error(f'Неудалось получить ответ от reranker. Ошибка: {er}')
            return
        else:
            error = response.get('error') if isinstance(response, dict) else None
                    
            if error:
                logging.error(f'Получили ошибку от reranker. Error: {error}')
                        
                return
            
            elif response.get('data_to_sparse') is None:
                logging.error(f'Реранкер вернул None. Error: {response}')
                
                return 
        
        return response
    
    async def health_check(self):
        try:
            async with request.session.get(url=f'{self.url}/health/') as resp:
                await resp.text(encoding='utf-8')
                        
        except Exception as er:
            logging.error(f'Неудалось получить ответ от health. Ошибка: {er}')
            return
        
        return True

    async def health_loop(self):
        counter = 1
        
        while True:
            logging.info(f'Проверка запуска сервиса infinity №{counter}')
            result = await self.health_check()
            
            if result:
                break
            
            counter += 1
            
            await asyncio.sleep(5)

        logging.info('Сервис infinity запущен')
        
        
embed_and_rerank = Infinity()