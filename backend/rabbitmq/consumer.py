from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
import logging


async def on_message(message: AbstractIncomingMessage):
    ...
    
    
async def consume_messages(channel: AbstractRobustChannel, queue_name: str, exchange_name: str, routing_key: str) -> None:    
    await channel.set_qos(prefetch_count=30)
    
    queue = await channel.declare_queue(name=queue_name, durable=True)
    exchange = await channel.declare_exchange(name=exchange_name)
    
    await queue.bind(exchange, routing_key=routing_key)
    
    logging.info(f'Consumer начинает свою работу с очередью {queue_name} и exchange {exchange_name}')
    
    await queue.consume(on_message)