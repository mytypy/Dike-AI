import asyncio
import aio_pika
import logging
from models.settings import RabbitMqSettings
from aio_pika.abc import AbstractRobustChannel, AbstractRobustExchange, AbstractRobustQueue, AbstractRobustConnection


class RabbitMQClient:
    
    def __init__(self):
        self.settings = RabbitMqSettings()
        self.channel: AbstractRobustChannel | None = None
        self.exchange: AbstractRobustExchange | None = None
        self.main_queue: AbstractRobustQueue | None = None 
        self.retry_queue: AbstractRobustQueue | None = None 
        self.__connection: AbstractRobustConnection | None = None
        self.headers = {
            'count': 0
        }
        
    async def __get_connection(self, **kwargs) -> AbstractRobustConnection:
        return await aio_pika.connect_robust(**kwargs)
    
    async def close(self):
        if self.__connection:
            await self.__connection.close()
        
    async def __connect(self, retries_for_connect: int):
        for i in range(1, retries_for_connect + 1):
            logging.info(f'Пробуем подключиться к RabbitMQ. Попытка №{i}')
            
            try:
                self.__connection: AbstractRobustConnection | None = await self.__get_connection(host=self.settings.HOST, port=self.settings.PORT,
                                                      login=self.settings.DEFAULT_USER, password=self.settings.DEFAULT_PASS)
                break
            except Exception as er:
                if self.__connection:
                    await self.__connection.close()
                    
                await asyncio.sleep(2)
                    
                logging.error(f'Ошибка при подключении. Ошибка: {er}')
        else:
            raise RuntimeError('Неудалось подключиться к RabbitMQ')
        
        logging.info('Успешно подключились к RabbitMQ!')
            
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
            
    async def __create_exchange(self, name: str, retries_for_exchange: int):
        for i in range(1, retries_for_exchange + 1):
            logging.info(f'Пробуем создать exchange RabbitMQ. Попытка №{i}')
            try:
                self.exchange = await self.channel.declare_exchange(name=name)           
                break
            except Exception as er:
                if self.__connection:
                    await self.__connection.close()
                        
                logging.error(f'Ошибка при создании exchange. Ошибка: {er}')
        else:
            raise RuntimeError('Неудалось создать exchange RabbitMQ')
            
        logging.info('Успешно создали exchange в RabbitMQ!')
    
    async def __make_queues(self, retries_for_queues: int):
        for i in range(1, retries_for_queues + 1):
            logging.info(f'Пробуем создать очереди RabbitMQ. Попытка №{i}')
            try:
                self.main_queue = await self.channel.declare_queue(
                    self.settings.SET_NEWS_QUEUE,
                    durable=True,
                    arguments={
                        "x-dead-letter-exchange": self.exchange.name,
                        "x-dead-letter-routing-key": self.settings.RETRY_NEWS_ROUTING_KEY # Отправляем в другую очередь retry по ее routing key
                    }
                )

                self.retry_queue = await self.channel.declare_queue(
                    self.settings.RETRY_NEWS_QUEUE,
                    durable=True,
                    arguments={
                        "x-message-ttl": 300000,
                        "x-dead-letter-exchange": self.exchange.name,
                        "x-dead-letter-routing-key": self.settings.SET_NEWS_ROUTING_KEY # Отправляем в основную очередь main по ее routing key
                    }
                )

                await self.main_queue.bind(exchange=self.exchange, routing_key=self.settings.SET_NEWS_ROUTING_KEY)
                await self.retry_queue.bind(exchange=self.exchange, routing_key=self.settings.RETRY_NEWS_ROUTING_KEY)
                
                break
            except Exception as er:
                if self.__connection:
                    await self.__connection.close()
                if self.main_queue:
                    await self.main_queue.delete()
                if self.retry_queue:
                    await self.retry_queue.delete()
                        
                logging.error(f'Ошибка при создании очередей. Ошибка: {er}')
        else:
            raise RuntimeError('Неудалось создать очередь RabbitMQ')
            
        logging.info('Успешно создали очередь в RabbitMQ!')
        
    async def init(self, retries_for_connect: int = 10, retries_for_channel: int = 5, retries_for_exchange: int = 5, retries_for_queues: int = 10):        
        await self.__connect(retries_for_connect=retries_for_connect)
        await self.__create_channel(retries_for_channels=retries_for_channel)
        await self.__create_exchange(name=self.settings.EXCHANGE, retries_for_exchange=retries_for_exchange)
        await self.__make_queues(retries_for_queues=retries_for_queues)
        

rabbitmq = RabbitMQClient()