import time
import logging
import json
from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
from graph_st import graph
from models.agents_models import ExpertOpinion, FactForUser
from models.models import AgentsState
from constants.constants import SAFETY_MESSAGE
from functions.redis.redis_con import redis
from functions.dike_requests.bot_requests import send_response
from db.requests import database


async def run_agents(question: str, user_id: int):
    start = time.time()
    
    final_state = await graph.ainvoke({'meta': {'start_user_query': question, 'user_id': user_id}})
    try:
        ...
    except Exception as er:
        end = time.time()
        time_response = end - start
        logging.error(er)
                
        return {'expert': f'{er}', 'verdict': 'ОШИБКА', 'time_response': time_response, 'confidence': 100.0, 'facts': [], 'user_id': user_id}
    else:
        safety_result = final_state['agent']['safety_result']
        logging.info(f'Рассуждение модератора: {safety_result.reason}')
        
        end = time.time()
        time_response = end - start
        
        if safety_result.is_safe:
            logging.info(final_state)
            agent: AgentsState = final_state['agent']
            facts_for_user: FactForUser = agent['facts_for_user']
            expert: ExpertOpinion = agent['expert_opinion']
            sorted_facts = [i for i in facts_for_user if i in expert.facts_ids]
                        
            return {'facts': sorted_facts, 'expert': expert.response,
                    'time_response': time_response, 'user_id': user_id,
                    'verdict': expert.verdict, 'confidence': expert.confidence}

        return {'expert': SAFETY_MESSAGE, 'verdict': 'ОШИБКА', 'time_response': time_response, 'confidence': 100.0, 'facts': [], 'user_id': user_id}
    

async def on_message(message: AbstractIncomingMessage):
    decode_msg = message.body
    json_msg = json.loads(decode_msg)
    user_id = int(json_msg.get('user_id'))
    user_question = json_msg.get('question')
    
    logging.info(f'Сообщение пользователя с id: {user_id}\n{user_question}')
    
    response = await run_agents(question=user_question, user_id=user_id)
    await database.init_db()
    
    question_id = await database.set_data(user_id=user_id, facts=response['facts'],
                            expert=response['expert'], user_question=user_question,
                            verdict=response['verdict'], confidence=response['confidence'])
    
    logging.info(f'ОТВЕТИЛ ЗА: {response['time_response']}')
    if json_msg.get('from_out') == 'bot':
        await send_response(data={'expert': response['expert'],
                                  'time_response': response['time_response'],
                                  'inline_id': json_msg.get('inline_id')
                                  }, path='send_data_from_complete_task')
        
        await redis.delete(f"task:{json_msg['task_id']}_{user_id}")
    else:
        
        await redis.set(f"task:{json_msg['task_id']}_{user_id}", question_id)
        await redis.expire(f"task:{json_msg['task_id']}_{user_id}", time=30)
    
    await message.ack()
    

async def consume_messages(channel: AbstractRobustChannel, queue_name: str, exchange_name: str, routing_key: str) -> None:    
    await channel.set_qos(prefetch_count=5)
    
    queue = await channel.declare_queue(name=queue_name, durable=True)
    exchange = await channel.declare_exchange(name=exchange_name)
    
    await queue.bind(exchange, routing_key=routing_key)
    
    logging.info('Consumer начинает свою работу')
    
    await queue.consume(on_message)