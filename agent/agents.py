import logging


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
from agent.error import error_invoke_handler


def finaly_expert(state: State):    
    agent = Agent(agent_name='Expert', model_name=MODEL_FOR_EXPERTING,
                  system_prompt=SYSTEM_PROMPT_FOR_EXPERT,
                  pydantic_object=ExpertOpinion)
    
    context, facts = union_context_for_expert(from_exctractor=state.from_exctractor)
    context = f'###ВОПРОС ПОЛЬЗОВАТЕЛЯ:{state.start_query}\n\n' + context
    
    logging.info(f'{agent} начал свою работу')
    
    result = agent.invoke({"input_data": context})
    
    return {'expert_opinion': result, 'indexing_facts': facts}
    
    
def parse_news(state: State):
    """
    Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []

    
    agent = Agent(agent_name='Parser', model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, system_prompt=SYSTEM_PROMPT_EXCTRACTOR,
                  pydantic_object=ContentAnalysis)
    
    logging.info(f'{agent} начал свою работу')
    
    for i in state.news:
        text = i['text']
        
        if not text or len(text) < 200:
            logging.warning(f"Скипаем статью {i['title']} — слишком короткий текст")
            continue
            
        elif "{" in text[:50] and "}" in text[:50]:
            logging.warning(f"Скипаем статью {i['title']} — похоже на код")
            continue
        
        logging.info(f'Ищем нужные нам данные в статье: {i['title']}')
        
        try:
            result = make_chunks_and_go_model(agent=agent, text=text)
        except Exception as er:
            logging.error(f'Получили ошибку на статье: {i['title']}...{er}. Пробуем еще раз...')
            
            counter = 1
            max_retries = 3
            
            while counter <= max_retries:
                try:
                    logging.info(f'Попытка №{counter}...')
                    result: ContentAnalysis = make_chunks_and_go_model(agent=agent, text=text)
                    
                    if result:
                        from_exctraction.append(result)
                        break
                    
                except Exception as er:
                    counter += 1
                    logging.error(f'Ошибка парсинга (попытка {counter-1}): {er}')
            
            else:
                logging.error(f"Не удалось распарсить статью {i['title']} после {max_retries} попыток. Пропускаем.")
                continue
        else:
            from_exctraction.append(result)
    
    return {'from_parse_news': state.news, 'from_exctractor': from_exctraction}


def site_parser(state: State):
    logging.info('Парсим текст новостей')
    news_for_sorting = get_news(state.validated_titles.results, state.search_data)
    news = parse_text(news_for_sorting)
    
    return {'news': news}


@error_invoke_handler 
def news_selection(state: State):
    """
    News expert - это агент, который отбирает новости под вопрос пользователя
    """
    agent = Agent(agent_name='News expert', model_name=MODEL_FOR_NEWS_SELECTION, system_prompt=SYSTEM_PROMPT_FOR_NEWS_SELECTION,
                  pydantic_object=ResultsOutput
                  )
    
    input_data = f"""
Вопрос пользователя: {state.query}

Snippets List:
{format_snippets(state.search_data)}
    """
    logging.info(input_data)
    result: ResultsOutput = agent.invoke({
        "input_data": input_data
    })
    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    logging.info(f'{agent} отработал: осталось {len(result.results)} новостей из {len(state.search_data)}')
    
    
    return {'validated_titles': result}


@error_invoke_handler
def genertae_valid_question(state: State):
    """
    Prompt engineer - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    if state.start_query and state.query:
        query = state.query
    else:
        query = state.start_query
        
    agent = Agent(agent_name='Prompt engineer', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
                  pydantic_object=ResponseQuestionOutput
                  )

    logging.info(f'{agent} получил на вход: {query}')

    result: ResponseQuestionOutput = agent.invoke({
        "input_data": query,
    })
    
    result.response = result.response.capitalize()
    logging.info(f'Получили ответ от {agent}: {result}')
    
    return {'query': result}