import logging
import asyncio


from models.agents_models import ContentAnalysis, ResultsOutput, ResponseQuestionOutput, ContentAnalysis, ExpertOpinion, SafetyOutput
from models.models import State
from constants.constants import ( 
    MODEL_FOR_PROMPT_ENGINEERING,
    MODEL_FOR_NEWS_SELECTION,
    MODEL_FOR_COLLECTING_DATA_FROM_SITES,
    MODEL_FOR_EXPERTING,
    FULL_URL,
    BREAKING_NEWS_WARNING, 
    FROM_NODE_MESSAGES,
    AGENT_SELECTOR_INPUT_DATA,
    BASE_ERROR_MESSAGE, 
    SETTINGS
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
from functions.chunks.chunkers import make_chunks_and_go_model
from agent.agent import Agent
from agent.error import ai_retryies


async def agent_expert(state: State):    
    agent = Agent(agent_name='Expert', model_name=MODEL_FOR_EXPERTING,
                  system_prompt=SYSTEM_PROMPT_FOR_EXPERT,
                  pydantic_object=ExpertOpinion,
                  url=FULL_URL,
                  temperature=0.25,
                  top_p=0.85)
    

    context, for_user = await asyncio.to_thread(union_context_for_expert, from_exctractor=state.agent.from_exctractor)
    for_agent = f'###ВОПРОС ПОЛЬЗОВАТЕЛЯ:{state.meta.start_user_query}\n\n'
    
    if state.search.is_white_list:
        for_agent += '\n\n-----ПРОВЕРЕННЫЕ ИСТОЧНИКИ-----\n\n'
    
    for_agent += context
        
    
    logging.info(f'{agent} начал свою работу')
    # await send_action_to_user(message=f'Подвожу итоги.', user_id=state.user_id)

    result: ResponseQuestionOutput = await ai_retryies(
            max_retries=7,
            agent=agent,
            error_msg=f'Получили ошибку у {agent}',
            final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
            data_for_agent={"input_data": for_agent}
            )
    
    if state.agent.query.time_range == 'day':
        result.response += f"\n\n{BREAKING_NEWS_WARNING}"
    
    new_agent = state.agent.model_copy(
        update={'expert_opinion': result, 'facts_for_user': for_user}
    )
    return {'agent': new_agent, 'noda': {'prev_noda': 'expert'}}
    
    
async def agent_news_parser(state: State):
    """
    News Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []

    agent = Agent(agent_name='News Parser', model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, system_prompt=SYSTEM_PROMPT_EXCTRACTOR,
                  pydantic_object=ContentAnalysis,
                  url=FULL_URL,
                  temperature=0.1)
    
    logging.info(f'{agent} начал свою работу')
    
    tasks = []
    
    for news in state.agent.news:
        logging.info(f'Подготовка задачи для статьи: {news["title"]}')
        tasks.append(make_chunks_and_go_model(agent=agent, news=news))
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    for i, result in enumerate(results):
        if isinstance(result, Exception):
            logging.error(f"Критическая ошибка при обработке статьи '{state.agent.news[i]['title']}': {result}")
        else:
            from_exctraction.append(result)
    
    new_agent = state.agent.model_copy(
        update={'from_exctractor': from_exctraction}
    )            
    return {'agent': new_agent, 'noda': {'prev_noda': 'news_parser'}}


async def site_parser(state: State):
    logging.info('Парсим текст новостей')
    
    news_for_sorting = await asyncio.to_thread(get_news, state.agent.validated_titles.results, state.search.search_data)

    news = await parse_text(sites=news_for_sorting)
    
    if len(news) == 0:
        new_meta = state.meta.model_copy(
            update={'counter': state.meta.counter + 1}
        )
        
        return {'meta': new_meta}
    

    new_agent = state.agent.model_copy(
        update={'news': news}
    )
    
    return {'agent': new_agent, 'noda': {'prev_noda': 'site_parser'}}


async def agent_news_selector(state: State):
    """
    News Selector - это агент, который отбирает новости под вопрос пользователя
    """
    agent = Agent(agent_name='News Selector', model_name=MODEL_FOR_NEWS_SELECTION, system_prompt=SYSTEM_PROMPT_FOR_NEWS_SELECTION,
                  pydantic_object=ResultsOutput,
                  url=FULL_URL,
                  temperature=0.1
                  )
    
    snippets = await asyncio.to_thread(format_snippets, state.search.search_data)
    input_data = AGENT_SELECTOR_INPUT_DATA.format(user_question=state.agent.query, snippets=snippets)
     
    result: ResultsOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                        final_err=BASE_ERROR_MESSAGE.format(agent=agent, admin=SETTINGS.TELEGRAM_ADMIN),
                                        data_for_agent={"input_data": input_data})

    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    ln_result = len(result.results)
    logging.info(f'{agent} отработал: осталось {ln_result} новостей из {len(state.search.search_data)}')
    
    if ln_result == 0:
        logging.info('Слишклм мало результатов. Вызываю промпт инженера')
        
        new_meta = state.meta.model_copy(
            update={'counter': state.meta.counter + 1}
        )
        
        return {'meta': new_meta}
    
    new_agent = state.agent.model_copy(
        update={'validated_titles': result}
    )
        
    return {'agent': new_agent, 'noda': {'prev_noda': 'news_selector'}}


async def agent_prompt_engineer(state: State):
    """
    Prompt engineer - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    prev_noda = state.noda.prev_noda
    
    if prev_noda == 'search' or prev_noda == 'news_selector':
        query = FROM_NODE_MESSAGES[prev_noda].format(start_query=state.meta.start_user_query, engineer_response=state.agent.query.response)
    else:
        query = state.meta.start_user_query
    
    agent = Agent(agent_name='Prompt engineer', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
                  pydantic_object=ResponseQuestionOutput,
                  url=FULL_URL,
                  temperature=0.2,
                  top_p=0.9
                  )

    logging.info(f'{agent} получил на вход: {query}.')
    
    result: ResponseQuestionOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                                 final_err=BASE_ERROR_MESSAGE.format(agent=agent, admin=SETTINGS.TELEGRAM_ADMIN),
                                                 data_for_agent={"input_data": query})
    
    new_agent = state.agent.model_copy(
        update={'query': result}
    )
    
    return {'agent': new_agent, 'noda': {'prev_noda': 'prompt_engineer'}}


async def agent_moderator(state: State):
    """
    Moderator - это агент, который отклоняет опасные или вопросы, которые не подходят по теме
    """
    query = state.meta.start_user_query
    
    agent = Agent(agent_name='Moderator', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_MODERATOR,
                  pydantic_object=SafetyOutput,
                  url=FULL_URL,
                  temperature=0)
    
    logging.info(f'{agent} получил на вход: {query}.')
    
    result: SafetyOutput = await ai_retryies(max_retries=7, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                                 final_err=BASE_ERROR_MESSAGE.format(agent=agent, admin=SETTINGS.TELEGRAM_ADMIN),
                                                 data_for_agent={"input_data": query})
    
    new_agent = state.agent.model_copy(
        update={"safety_result": result}
    )
    return {'agent': new_agent, 'noda': {'prev_noda': 'moderator'}}