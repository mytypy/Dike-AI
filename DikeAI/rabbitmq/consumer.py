import time
import logging
import json
from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
from graph_st import graph
from models.models import ExpertOpinion
from functions.dike_requests.bot_requests import send_response
from constants.constants import SAFETY_MESSAGE, MQ_EXCHANGE, MQ_QUEUE, MQ_ROUTING_KEY


async def run_agents(question: str, user_id: int):
    start = time.time()
    try:
        final_state = await graph.ainvoke({'start_query': question, 'user_id': user_id})
    except Exception as er:
        end = time.time()
        time_response = end - start
        logging.error(er)
        
        return {'error': f'{er}', 'dev': f'{er}', 'time_response': time_response, 'user_id': user_id}
    else:
        safety_result = final_state['safety_result']
        logging.info(f'Рассуждение модератора: {safety_result.reason}')
        
        end = time.time()
        time_response = end - start
        
        if safety_result.is_safe:
            indexing_facts = final_state['indexing_facts']
            expert: ExpertOpinion = final_state['expert_opinion']

            return {'verdict': expert.verdict, 'facts': indexing_facts, 'expert': expert.response, 'fact_ids': expert.facts_ids, 'time_response': time_response, 'user_id': user_id}

        return {'error': SAFETY_MESSAGE, 'dev': '', 'time_response': time_response, 'user_id': user_id}
    

async def on_message(message: AbstractIncomingMessage):
    decode_msg = message.body
    json_msg = json.loads(decode_msg)
    
    logging.info(f'Сообщение пользователя с id: {json_msg.get('user_id')}\n{json_msg.get('question')}')
    response = await run_agents(question=json_msg['question'], user_id=json_msg['user_id'])
    path = 'send_data_from_error_task' if response.get('error') else 'send_data_from_complete_task'
    
    await send_response(data=response, path=path)
    await message.ack()
    
    
async def consume_messages(channel: AbstractRobustChannel) -> None:
    await channel.set_qos(prefetch_count=5)
    
    queue = await channel.declare_queue(name=MQ_QUEUE, durable=True)
    exchange = await channel.declare_exchange(name=MQ_EXCHANGE)
    
    await queue.bind(
        exchange=exchange,
        routing_key=MQ_ROUTING_KEY
    )
    
    logging.info('Consumer начинает свою работу')
    await queue.consume(on_message)