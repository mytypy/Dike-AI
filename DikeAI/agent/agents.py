import logging
import asyncio


from models.models import ContentAnalysis, ResultsOutput, ResponseQuestionOutput, State, ContentAnalysis, ExpertOpinion, SafetyOutput
from constants.constants import ( 
    MODEL_FOR_PROMPT_ENGINEERING,
    MODEL_FOR_NEWS_SELECTION,
    MODEL_FOR_COLLECTING_DATA_FROM_SITES,
    MODEL_FOR_EXPERTING,
    FULL_URL,
    BREAKING_NEWS_WARNING
    )
from constants.prompts import (
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
    SYSTEM_PROMPT_EXCTRACTOR, 
    SYSTEM_PROMPT_FOR_EXPERT,
    SYSTEM_PROMPT_FOR_MODERATOR
)
from functions.functions import(
    format_snippets,
    format_snippets,
    get_news,
    union_context_for_expert
)
from functions.dike_requests.site_requests import parse_text
from functions.dike_requests.bot_requests import send_action_to_user
from functions.chunks.chunkers import make_chunks_and_go_model
from agent.agent import Agent
from agent.error import ai_retryies


async def finaly_expert(state: State):    
    agent = Agent(agent_name='Expert', model_name=MODEL_FOR_EXPERTING,
                  system_prompt=SYSTEM_PROMPT_FOR_EXPERT,
                  pydantic_object=ExpertOpinion,
                  url=FULL_URL,
                  temperature=0.25,
                  top_p=0.9)
    
    context, for_user = await asyncio.to_thread(union_context_for_expert, from_exctractor=state.from_exctractor, news=state.news)
    context = f'###ВОПРОС ПОЛЬЗОВАТЕЛЯ:{state.start_query}\n\n' + context
    
    if state.is_info_from_white_list:
        context += '-----ПРОВЕРЕННЫЕ ИСТОЧНИКИ-----\n\n'
    
    logging.info(f'{agent} начал свою работу')
    # await send_action_to_user(message=f'Подвожу итоги.', user_id=state.user_id)

    result: ResponseQuestionOutput = await ai_retryies(
            max_retries=7,
            agent=agent,
            error_msg=f'Получили ошибку у {agent}',
            final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
            data_for_agent={"input_data": context}
            )
    
    if state.query.time_range == 'day':
        result.response += f"\n\n{BREAKING_NEWS_WARNING}"
    
    return {'expert_opinion': result, 'facts_for_user': for_user}
    
    
async def parse_news(state: State):
    """
    Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []

    agent = Agent(agent_name='Parser', model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, system_prompt=SYSTEM_PROMPT_EXCTRACTOR,
                  pydantic_object=ContentAnalysis,
                  url=FULL_URL,
                  temperature=0.1)
    
    logging.info(f'{agent} начал свою работу')
    
    tasks = []
    # await send_action_to_user(message=f'Начинаю собирать факты из сайтов.', user_id=state.user_id)
    
    for i in state.news:
        print(i)
        text = i['text']
        logging.info(f'Подготовка задачи для статьи: {i["title"]}')
        tasks.append(make_chunks_and_go_model(agent=agent, text=text, title=i['title'], link=i['link']))
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logging.error(f"Критическая ошибка при обработке статьи '{state.news[i]['title']}': {result}")
        else:
            from_exctraction.append(result)
            
    return {'from_parse_news': state.news, 'from_exctractor': from_exctraction}


async def site_parser(state: State):
    logging.info('Парсим текст новостей')
    
    news_for_sorting = await asyncio.to_thread(get_news, state.validated_titles.results, state.search_data)
    # news = await asyncio.to_thread(parse_text, news_for_sorting)
    news = await parse_text(sites=news_for_sorting)
    
    if len(news) == 0:
        # await send_action_to_user(message=f'Неудалось спарсить текст с сайтов. Пробую еще раз', user_id=state.user_id)

        return {'news': news, 'counter': state.counter + 1}
    
    return {'news': news, 'counter': 0}


async def news_selection(state: State):
    """
    News Selection - это агент, который отбирает новости под вопрос пользователя
    """
    agent = Agent(agent_name='News Selection', model_name=MODEL_FOR_NEWS_SELECTION, system_prompt=SYSTEM_PROMPT_FOR_NEWS_SELECTION,
                  pydantic_object=ResultsOutput,
                  url=FULL_URL,
                  temperature=0.1
                  )
    
    input_data = f"""Вопрос пользователя: {state.query}

Snippets List:
{await asyncio.to_thread(format_snippets, state.search_data)}
    """    
    result: ResultsOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                        final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
                                        data_for_agent={"input_data": input_data})

    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    logging.info(f'{agent} отработал: осталось {len(result.results)} новостей из {len(state.search_data)}')
    # await send_action_to_user(message=f'{agent} отбираю новости, которые подходят под ваш вопрос.', user_id=state.user_id)
    
    return {'validated_titles': result}


async def genertae_valid_question(state: State):
    """
    Prompt engineer - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    if state.start_query and state.query:
        query = f"""
Оригинальный вопрос пользователя: '{state.start_query}'.
Твой прошлый поисковый запрос '{state.query.response}' не дал никаких результатов в Google.
Придумай СОВЕРШЕННО ДРУГОЙ, более широкий или альтернативный поисковый запрос.
"""
    else:
        query = state.start_query
    
    agent = Agent(agent_name='Prompt engineer', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
                  pydantic_object=ResponseQuestionOutput,
                  url=FULL_URL,
                  temperature=0.2,
                  top_p=0.9
                  )

    logging.info(f'{agent} получил на вход: {query}.')
    # await send_action_to_user(message=f'{agent} получил на вход вопрос.', user_id=state.user_id)
    
    result: ResponseQuestionOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                                 final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
                                                 data_for_agent={"input_data": query})
    
    result.response = result.response.capitalize()
    # await send_action_to_user(message=f'Получил ответ от {agent}.', user_id=state.user_id)
    
    return {'query': result}


async def safety_filter(state: State):
    """
    Moderator - это агент, который отклоняет опасные или вопросы, которые не подходят по теме
    """
    query = state.start_query
    agent = Agent(agent_name='Moderator', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_MODERATOR,
                  pydantic_object=SafetyOutput,
                  url=FULL_URL,
                  temperature=0.1)
    
    logging.info(f'{agent} получил на вход: {query}.')
    
    result: SafetyOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                                 final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
                                                 data_for_agent={"input_data": query})
    # await send_action_to_user(message=f'Мысли модератора:\n\n{result.reason}', user_id=state.user_id)
    
    return {'safety_result': result}