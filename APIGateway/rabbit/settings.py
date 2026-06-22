import logging
import asyncio
import aio_pika
from aio_pika.abc import AbstractRobustConnection
from models.settings import AppSettings


class RabbitMQClient:
    
    def __init__(self):
        self.settings = AppSettings()
    
    async def __get_connection(self, **kwargs) -> AbstractRobustConnection:
        return await aio_pika.connect_robust(**kwargs)
    
    async def close(self):
        if self.__connection:
            await self.__connection.close()
        
    async def __connect(self, retries_for_connect: int):
        for i in range(1, retries_for_connect + 1):
            logging.info(f'Пробуем подключиться к RabbitMQ. Попытка №{i}')
            connection = None
            
            try:
                connection: AbstractRobustConnection | None = await self.__get_connection(host=self.settings.HOST, port=self.settings.PORT,
                                                      login=self.settings.DEFAULT_USER, password=self.settings.DEFAULT_PASS)
                
                break
            except Exception as er:
                if connection:
                    await connection.close()
                    
                logging.error(f'Ошибка при подключении. Ошибка: {er}')
        else:
            raise RuntimeError('Неудалось подключиться к RabbitMQ')
        
        logging.info('Успешно подключились к RabbitMQ!')
        
        return connection
            
    async def __create_channel(self, retries_for_channels: int):
        for i in range(1, retries_for_channels + 1):
            logging.info(f'Пробуем создать каналы RabbitMQ. Попытка №{i}')
            try:
                
                self.channel = await self.__connection.channel()
                
                break
            except Exception as er:
                if self.__connection:
                    await self.__connection.close()
                    
                logging.error(f'Ошибка при создании канала. Ошибка: {er}')
        else:
            raise RuntimeError('Неудалось создать канал RabbitMQ')
        
        logging.info('Успешно создали канал в RabbitMQ!')
    
    
    async def get_exchange(self, name: str, retries_for_exchange: int):
        for i in range(1, retries_for_exchange + 1):
            logging.info(f'Попытка №{i}. Пробуем получить exchange: |< {name} >| созданный DikeAI')
            try:
                channel = await self.get_channel()
                await channel.get_exchange(name=name)
                
                break
            except Exception as er:
                logging.error(f'Неудалось получить exchange, созданный DikeAI. Пробуем еще раз. Ошибка: {er}')
                await asyncio.sleep(3)
        else:
            raise RuntimeError("Exchange недоступен")
        
        logging.info(f'Получили {name} exchange')
        
    async def init(self, retries_for_connect: int = 10, retries_for_channels: int = 5, retries_for_exchange: int = 5):        
        self.__connection = await self.__connect(retries_for_connect=retries_for_connect)
        await self.__create_channel(retries_for_channels=retries_for_channels)
        name = self.settings.EXCHANGE
        
        await self.get_exchange(name=name, retries_for_exchange=retries_for_exchange)
        
    async def get_channel(self):
        logging.info(self.channel.get_exchange)
        return self.channel
    
    
rabbitmq = RabbitMQClient()