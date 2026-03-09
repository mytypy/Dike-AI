import logging
from models.models import ContentAnalysis, FinalSummary
from constants.constants import (
        MODEL_FOR_COLLECTING_DATA_FROM_SITES,
        SEMAPHORE,
        FULL_URL
        )
from constants.prompts import SYSTEM_PROMPT_FOR_SUMMARY
from agent.agent import Agent
from langchain_text_splitters import RecursiveCharacterTextSplitter
from agent.error import ai_retryies
from functions.functions import normalize_data_combined


async def make_chunks_and_go_model(agent: Agent, text: str, title: str, link: str):
    async with SEMAPHORE:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=5000,
            chunk_overlap=600,  
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        claims = []
        summary_list = []
        tones = []
        MAX_RETRIES = 5
        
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
            return result
        
        for index, chunk in enumerate(texts):
            logging.info(f'<make_chunks_and_go_model> итерация с чанком №{index} из {lent_txt}...Статья |{link}|.')    
            if index == 5:
                break
            try:
                result = await ai_retryies(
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
                claims.extend(result.key_claims)
        
        if len(summary_list) == 0:
            raise RuntimeError('Не удалось распарсить факты ни из одного чанка. Обратитесь к @zxcmeee')
        
        normalized_text = normalize_data_combined(summary_list, tones)
        
        mid_agent = Agent(
            agent_name='Middleware summary',
            model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, 
            system_prompt=SYSTEM_PROMPT_FOR_SUMMARY, 
            pydantic_object=FinalSummary,
            url=FULL_URL,
            temperature=0.1
        )
        
        logging.info(f'Суммаризуем все данные summary | tones.Статья |{link}|.')
        
        try:
            mid_result = await ai_retryies(
                max_retries=MAX_RETRIES, 
                agent=mid_agent, 
                error_msg=f'Получили ошибку у Middleware summary. Статья |{link}|.',
                final_err=f'Не удалось получить ответ после {MAX_RETRIES} от {mid_agent}. Статья |{link}|. Обратитесь к @zxcmeee',
                data_for_agent={'input_data': normalized_text}
            )
            final_summary = mid_result.summary
            final_tone = mid_result.tone
            
        except Exception as e:
            logging.error(f'Middleware agent упал: {e}. Статья |{link}|.')
            
            final_summary = summary_list[0] 
            final_tone = tones[0]
        
        return ContentAnalysis(
            summary=final_summary,
            key_claims=claims,
            tone=final_tone
        )