import aio_pika
import logging
from aio_pika.abc import AbstractRobustConnection
from models.settings import RabbitMqSettings


class RabbitMQClient:
    
    def __init__(self):
        self.settings = RabbitMqSettings()
    
    async def __get_connection(self, **kwargs) -> AbstractRobustConnection:
        return await aio_pika.connect_robust(**kwargs)
    
    async def close(self):
        if self.__connection:
            await self.__connection.close()
        
    async def __connect(self, retries_for_connect: int):
        for i in range(1, retries_for_connect + 1):
            logging.info(f'Пробуем подключиться к RabbitMQ. Попытка №{i}')
            connection: AbstractRobustConnection | None = None
            try:
                connection = await self.__get_connection(host=self.settings.HOST, port=self.settings.PORT,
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
            logging.info(f'Пробуем создать канал RabbitMQ. Попытка №{i}')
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
        
    async def init(self, retries_for_connect: int = 10, retries_for_channels: int = 5):        
        self.__connection = await self.__connect(retries_for_connect=retries_for_connect)
        await self.__create_channel(retries_for_channels=retries_for_channels)
    
    @property
    async def get_channel(self):
        return self.channel
    
    
rabbitmq = RabbitMQClient()