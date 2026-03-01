import logging
import asyncio


from models.models import ContentAnalysis, ResultsOutput, ResponseQuestionOutput, State, ContentAnalysis, ExpertOpinion
from constants.constants import ( 
    MODEL_FOR_PROMPT_ENGINEERING,
    MODEL_FOR_NEWS_SELECTION,
    MODEL_FOR_COLLECTING_DATA_FROM_SITES,
    MODEL_FOR_EXPERTING
    )

from constants.prompts import (
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
    SYSTEM_PROMPT_EXCTRACTOR, 
    SYSTEM_PROMPT_FOR_EXPERT
)
from functions.functions import format_snippets, format_snippets, get_news, parse_text, make_chunks_and_go_model, union_context_for_expert
from agent.agent import Agent
from agent.error import ai_retryies


async def finaly_expert(state: State):    
    agent = Agent(agent_name='Expert', model_name=MODEL_FOR_EXPERTING,
                  system_prompt=SYSTEM_PROMPT_FOR_EXPERT,
                  pydantic_object=ExpertOpinion,
                  temperature=0.6,
                  top_p=0.9)
    
    context, facts = await asyncio.to_thread(union_context_for_expert, from_exctractor=state.from_exctractor)
    context = f'###ВОПРОС ПОЛЬЗОВАТЕЛЯ:{state.start_query}\n\n' + context
    
    logging.info(f'{agent} начал свою работу')
    result: ResponseQuestionOutput = await ai_retryies(
            max_retries=5,
            agent=agent,
            error_msg=f'Получили ошибку у {agent}',
            final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
            data_for_agent={"input_data": context}
            )
    
    return {'expert_opinion': result, 'indexing_facts': facts}
    
    
async def parse_news(state: State):
    """
    Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []

    
    agent = Agent(agent_name='Parser', model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, system_prompt=SYSTEM_PROMPT_EXCTRACTOR,
                  pydantic_object=ContentAnalysis,
                  temperature=0.4)
    
    logging.info(f'{agent} начал свою работу')
    
    tasks = []
    print(state.news)
    for i in state.news:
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
    news = await asyncio.to_thread(parse_text, news_for_sorting)
    
    if len(news) == 0:
        return {'news': news, 'counter': state.counter + 1}
    
    return {'news': news, 'counter': 0}


async def news_selection(state: State):
    """
    News expert - это агент, который отбирает новости под вопрос пользователя
    """
    agent = Agent(agent_name='News Selection', model_name=MODEL_FOR_NEWS_SELECTION, system_prompt=SYSTEM_PROMPT_FOR_NEWS_SELECTION,
                  pydantic_object=ResultsOutput,
                  temperature=0.4
                  )
    
    input_data = f"""Вопрос пользователя: {state.query}

Snippets List:
{await asyncio.to_thread(format_snippets, state.search_data)}
    """
    logging.info(input_data)
    
    result: ResultsOutput = await ai_retryies(max_retries=5, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                        final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
                                        data_for_agent={"input_data": input_data})

    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    logging.info(f'{agent} отработал: осталось {len(result.results)} новостей из {len(state.search_data)}')
    
    return {'validated_titles': result}


async def genertae_valid_question(state: State):
    """
    Prompt engineer - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    if state.start_query and state.query:
        query = state.query
    else:
        query = state.start_query
        
    agent = Agent(agent_name='Prompt engineer', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
                  pydantic_object=ResponseQuestionOutput,
                  temperature=0.9,
                  top_p=0.9
                  )

    logging.info(f'{agent} получил на вход: {query}')

    result: ResponseQuestionOutput = await ai_retryies(max_retries=5, agent=agent, error_msg=f'Получили ошибку у {agent}',
                                                 final_err=f'Неудалось получить ответ от {agent}. Обратитесь к @zxcmeee',
                                                 data_for_agent={"input_data": query})
    
    result.response = result.response.capitalize()
    logging.info(f'Получили ответ от {agent}: {result}')
    
    return {'query': result}