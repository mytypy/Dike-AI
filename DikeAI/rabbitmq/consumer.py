import time
import logging
import json
from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
from graph_st import graph
from models.agents_models import ExpertOpinion, FactForUser
from models.models import State
from constants.constants import SAFETY_MESSAGE
from functions.dike_requests.bot_requests import send_response
from .settings import rabbitmq
from .producer import set_user_producer


async def run_agents(question: str, user_id: int, redis_task: str):
    start = time.time()
    
    try:
        final_state: State = State.model_validate(await graph.ainvoke({'start_user_query': question, 'user_id': user_id, 'redis_task': redis_task}))
    except Exception as er:
        end = time.time()
        time_response = end - start
        logging.error(er)
                
        return {'expert': f'{er}', 'verdict': 'ОШИБКА', 'time_response': time_response, 'confidence': 100.0, 'facts': [], 'user_id': user_id}
    else:
        safety_result = final_state.safety_result
        logging.info(f'Рассуждение модератора: {safety_result.reason}')
        
        end = time.time()
        time_response = end - start
        
        if safety_result.is_safe:
            facts_for_user: list[FactForUser] = final_state.facts_for_user
            expert: ExpertOpinion = final_state.expert_opinion
            sorted_facts = [i.model_dump() for i in facts_for_user if i.source_number in expert.facts_ids]
            logging.info(facts_for_user)
            
            return {'facts': sorted_facts, 'expert': expert.response,
                    'time_response': time_response, 'user_id': user_id,
                    'verdict': expert.verdict, 'confidence': expert.confidence}

        return {'expert': SAFETY_MESSAGE, 'verdict': 'ОШИБКА', 'time_response': time_response, 'confidence': 100.0, 'facts': [], 'user_id': user_id}
    

async def on_message(message: AbstractIncomingMessage):
    decode_msg = message.body
    json_msg = json.loads(decode_msg)
    user_id = int(json_msg.get('user_id'))
    user_question = json_msg.get('question')
    
    redis_task = f"task:{json_msg['task_id']}_{user_id}"
    
    logging.info(f'Сообщение пользователя с id: {user_id}\n{user_question[:50]}...')
    
    response = await run_agents(question=user_question, user_id=user_id, redis_task=redis_task)
    
    await set_user_producer(user_id=user_id, facts=response['facts'],
                            expert=response['expert'], user_question=user_question,
                            verdict=response['verdict'], confidence=response['confidence'], task_id=redis_task)
        
    if json_msg.get('from_out') == 'bot':
        await send_response(data={'expert': response['expert'],
                                      'time_response': response['time_response'],
                                      'inline_id': json_msg.get('inline_id')
                                      }, path='send_data_from_complete_task')
    
    logging.info(f'ОТВЕТИЛ ЗА: {response['time_response']}')
    
    await message.ack()
    

async def consume_messages(queue_name: str, exchange_name: str, routing_key: str) -> None:    
    consumer_channel: AbstractRobustChannel = await rabbitmq.get_consumer_channel
    
    await consumer_channel.set_qos(prefetch_count=10)
    
    queue = await consumer_channel.declare_queue(name=queue_name, durable=True)
    exchange = await consumer_channel.declare_exchange(name=exchange_name)
    
    await queue.bind(exchange, routing_key=routing_key)
    
    logging.info(f'Consumer начинает свою работу с очередью {queue_name} и exchange {exchange_name}')
    
    await queue.consume(on_message)