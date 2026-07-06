import logging
from models.agents_models import ContentAnalysis, Facts, SearchData
from constants.constants import (
        MODEL_FOR_COLLECTING_DATA_FROM_SITES,
        FULL_URL
        )
from constants.prompts import SYSTEM_PROMPT_FOR_SUMMARY
from agent.agent import Agent
from langchain_text_splitters import RecursiveCharacterTextSplitter
from agent.error import ai_retryies
from functions.functions import normalize_data_for_chunker


async def make_chunks_and_go_model(agent: Agent, news: SearchData):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=5000,
        chunk_overlap=600,  
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    text = news.text
    link = news.link
    title = news.title
    
    summary_list = []
    tones = []
    declared_sources = []
    manipulation_markers = []
    verifiable_facts = []
    
    MAX_RETRIES = 7
        
    texts = text_splitter.split_text(text)
    lent_txt = len(texts)
        
    if lent_txt == 1:
        logging.info(f'Статья |{title}| пошла на анализ без чанков')
        result: ContentAnalysis = await ai_retryies(
            max_retries=MAX_RETRIES, 
            agent=agent, 
            error_msg=f'Ошибка у {agent}. Статья |{link}|',
            final_err=f'Не удалось получить ответ от {agent}. Статья |{link}|. Обратитесь к @zxcmeee',
            data_for_agent={'input_data': text}
        )
        return {'news': news, 'analyze': result}
        
    for index, chunk in enumerate(texts):
        logging.info(f'<make_chunks_and_go_model> итерация с чанком №{index} из {lent_txt}...Статья |{link}|.')    
            
        if index == 5:
            break
        try:
            result: ContentAnalysis = await ai_retryies(
                max_retries=MAX_RETRIES, 
                agent=agent, 
                error_msg=f'Получили ошибку на чанке: №{index}. Пробуем еще раз... Статья |{link}|.',
                final_err=f'Не удалось распарсить чанк №{index} после {MAX_RETRIES} попыток. Пропускаем. Статья |{link}|.',
                data_for_agent={'input_data': chunk}
            )
        except Exception as e:
            logging.warning(f'Чанк №{index} пропущен из-за ошибки: {e}')
        else:
            summary_list.append(result.summary)
            tones.append(result.tone)
            declared_sources.append(result.facts.declared_sources)
            manipulation_markers.append(result.facts.manipulation_markers)
            verifiable_facts.append(result.facts.verifiable_facts)
        
    if len(summary_list) == 0:
        raise RuntimeError('Не удалось распарсить факты ни из одного чанка. Обратитесь к @zxcmeee')
        
    normalized_text = normalize_data_for_chunker(summary=summary_list, tones=tones,
                                              declared_sources=declared_sources, manipulation_markers=manipulation_markers,
                                              verifiable_facts=verifiable_facts)
        
    mid_agent = Agent(
        agent_name='Middleware summary',
        model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, 
        system_prompt=SYSTEM_PROMPT_FOR_SUMMARY, 
        pydantic_object=ContentAnalysis,
        url=FULL_URL,
        temperature=0.1
    )
        
    logging.info(f'Суммаризуем все данные summary | tones.Статья |{link}|.')
        
    try:
        mid_result: ContentAnalysis = await ai_retryies(
            max_retries=MAX_RETRIES, 
            agent=mid_agent, 
            error_msg=f'Получили ошибку у Middleware summary. Статья |{link}|.',
            final_err=f'Не удалось получить ответ после {MAX_RETRIES} от {mid_agent}. Статья |{link}|. Обратитесь к @zxcmeee',
            data_for_agent={'input_data': normalized_text}
        )
        final_summary = mid_result.summary
        final_tone = mid_result.tone
        final_sources = mid_result.facts.declared_sources
        final_markers = mid_result.facts.manipulation_markers
        final_facts = mid_result.facts.verifiable_facts
            
    except Exception as e:
        logging.error(f'Middleware agent упал: {e}. Статья |{link}|.')
            
        final_summary = summary_list[0] 
        final_tone = tones[0]
        final_sources = declared_sources[0]
        final_markers = manipulation_markers[0]
        final_facts = verifiable_facts[0]
    
    return {'news': news, 'analyze': ContentAnalysis(
        summary=final_summary,
        facts=Facts(declared_sources=final_sources, manipulation_markers=final_markers, verifiable_facts=final_facts),
        tone=final_tone
    )}
