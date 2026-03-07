import uuid
import asyncio
import random
from aiohttp import ClientSession
import os
import shutil
import logging
import re
import trafilatura
from curl_cffi import AsyncSession
from curl_cffi.requests.impersonate import REAL_TARGET_MAP
from curl_cffi.requests.models import Response
from urllib.parse import urlparse
from random import shuffle
from typing import List, Dict
from models.models import State, Choicer, ContentAnalysis, FinalSummary
from constants.constants import (
        BLACKLIST,
        BLOCKED_EXTENSIONS,
        CLEAN_WRAP_RE,
        BLACKLIST_SUFFIXES,
        MODEL_FOR_COLLECTING_DATA_FROM_SITES,
        SEMAPHORE,
        SETTINGS,
        FULL_URL
        )
from constants.prompts import SYSTEM_PROMPT_FOR_SUMMARY
from DrissionPage import ChromiumPage, ChromiumOptions
from agent.agent import Agent
from langchain_text_splitters import RecursiveCharacterTextSplitter
from agent.error import ai_retryies


def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')


def normalize_url(raw: str) -> str:
    """Очищает URL от мусора по краям и добавляет схему, если её нет"""
    if not raw:
        return ""
    
    s = raw.strip()
    s = CLEAN_WRAP_RE.sub("", s)
    
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://', s):
        s = "http://" + s
        
    return s


def get_clean_hostname(netloc: str) -> str:
    """Удаляет порт и приводит к нижнему регистру"""
    
    if not netloc:
        return ""

    if ']' in netloc:
        return netloc.lower()
    
    return netloc.split(':')[0].lower()


def is_blacklisted(url: str) -> bool:
    """
    Проверяет, находится ли домен URL в черном списке.
    Работает для поддоменов автоматически (например, sub.youtube.com будет заблокирован)
    """
    if not url:
        return True

    norm_url = normalize_url(url)
    
    try:
        parsed = urlparse(norm_url)
    except ValueError:
        return True

    hostname = get_clean_hostname(parsed.netloc)
    
    if not hostname:
        return False

    if hostname in BLACKLIST:
        return True
    
    check_host = "." + hostname
    if check_host.endswith(BLACKLIST_SUFFIXES):
        return True

    return False


def has_blocked_extension(url: str) -> bool:
    """Проверяет расширение файла в пути URL"""
    if not url:
        return False
    
    norm = normalize_url(url)
    parsed = urlparse(norm)
    path = parsed.path.lower()
    
    return path.endswith(BLOCKED_EXTENSIONS)


def blacklist_filter(results: List[Dict], shuffle_results: bool = True) -> List[Dict]:
    """
    Фильтрует список словарей, удаляя те, у которых 'link' в черном списке
    """
    clean = []
    
    for obj in results:
        link = obj.get("link")
        
        if not link or has_blocked_extension(link) or is_blacklisted(link):
            continue
        
        clean.append(obj)
    
    if shuffle_results:
        shuffle(clean)
        
    logging.info(f'Фильтр отработал: осталось {len(clean)} из {len(results)}')
    
    return clean


async def fetch_site(s, site_data):
    link = site_data["link"]

    try:
        response = await s.get(
            link,
            impersonate=REAL_TARGET_MAP[random.choice(list(REAL_TARGET_MAP))],
            timeout=10
        )
    except Exception as er:
        logging.error(f'Ошибка: {er} у сайта {site_data['link']}')
        
        return

    content = trafilatura.extract(response.text)

    if not content or len(content) < 200:
        logging.warning(f"Скипаем статью {site_data['title']} — слишком короткий текст")
        logging.info(content)
            
    elif "{" in content[:50] and "}" in content[:50]:
        logging.warning(f"Скипаем статью {site_data['title']} — похоже на код")
        logging.info(content)
    else:
        site_data["text"] = content
    
    return site_data
    
    
async def parse_text(sites: List[dict]):    
    async with AsyncSession() as s:
        tasks = [
            fetch_site(s, site_data)
            for site_data in sites
        ]
    
        results = await asyncio.gather(*tasks)
    
    return [r for r in results if r]

    # async with AsyncSession() as s:        
    #     for index, site_data in enumerate(sites):
    #         link = site_data['link']
            
    #         response = await s.get(link, impersonate=REAL_TARGET_MAP[random.choice(list(REAL_TARGET_MAP))])
    #         # page.get(link, timeout=5, retry=1) 
    #         # page.scroll.down(500)
            
    #         content = trafilatura.extract(response.text)
            
    #         if not content or len(content) < 200:
    #             logging.warning(f"Скипаем статью {site_data['title']} — слишком короткий текст")
    #             logging.info(content)
    #             continue
            
    #         elif "{" in content[:50] and "}" in content[:50]:
    #             logging.warning(f"Скипаем статью {site_data['title']} — похоже на код")
    #             logging.info(content)
    #             continue
            
    #         else:
    #             sites[index].update({'text': content})
    #             new_sites.append(sites[index])
    
    # return new_sites
    
    # session_id = str(uuid.uuid4())[:8]
    # random_port = random.randint(10000, 20000)
    
    # profile_path = f'/tmp/drission_profile_{session_id}'
    
    # if os.path.exists(profile_path):
    #     shutil.rmtree(profile_path, ignore_errors=True)

    # co = ChromiumOptions()
    # co.set_browser_path('/usr/bin/chromium')
    # co.set_user_data_path(profile_path)
    # co.set_local_port(random_port)
    
    # co.headless(True)
    # co.set_argument('--no-sandbox')
    # co.set_argument('--disable-dev-shm-usage')
    # co.set_argument('--disable-gpu')

    # try:
    #     page = ChromiumPage(co)
    # except Exception as er:
    #     logging.error(f'Упал DrissionPage {er}')
        
    #     return []

    # new_sites = []
    
    # try:
    #     for index, site_data in enumerate(sites):
    #         link = site_data['link']
            
    #         page.get(link, timeout=5, retry=1)
    #         page.scroll.down(500)
            
    #         content = trafilatura.extract(page.html)
            
    #         if not content or len(content) < 200:
    #             logging.warning(f"Скипаем статью {site_data['title']} — слишком короткий текст")
    #             logging.info(content)
    #             continue
            
    #         elif "{" in content[:50] and "}" in content[:50]:
    #             logging.warning(f"Скипаем статью {site_data['title']} — похоже на код")
    #             logging.info(content)
    #             continue
            
    #         else:
    #             sites[index].update({'text': content})
    #             new_sites.append(sites[index])
                
    # finally:
    #     page.quit()
    #     if os.path.exists(profile_path):
    #         shutil.rmtree(profile_path, ignore_errors=True)
    
    # return new_sites
    
    
def get_news(choices: List[Choicer], search_news: List[dict]) -> List[dict]:
    news = []
    
    for obj in choices:
        news.append(search_news[obj.id])
        
    return news
    
    
async def route_research(state: State):
    data = state.search_data
    max_retries = 5

    if state.counter > max_retries:
        raise RuntimeError('Неудалось сформировать данные о новости/факте после 5 поптыок. Обратитесь к @zxcmeee')
    elif len(data) == 0:
        # await send_action_to_user(message='Неудалось сформировать данные о новости/факте. Повторяю попытку...', user_id=state.user_id)
        return 'retry'
    else:
        return 'ok'


async def route_news(state: State):
    downloaded_news = state.news
    max_retries = 3
    
    if state.counter > max_retries:
        raise RuntimeError('Не удалось скачать ни одну страницу после 5 попыток. Обратитесь к @zxcmeee')
    
    elif len(downloaded_news) > 0:
        return 'ok'
    
    else:
        # await send_action_to_user(message='Не удалось скачать ни одной страницы. Пробую перефразировать запрос...', user_id=state.user_id)
        logging.error("Не удалось скачать ни одной страницы. Пробую перефразировать запрос.")        
        return 'retry'
    
    
def normalize_data_combined(summary: List[str], tones: List[str]) -> str:
    combined_data = []
    
    for index, (text, tone) in enumerate(zip(summary, tones), start=1):
        combined_data.append(f"Часть {index} (Тон: {tone}):\n{text}\n")
    
    return "\n".join(combined_data)
    
    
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


def union_context_for_expert(from_exctractor: List[ContentAnalysis], news: list) -> tuple[str, list]:
    full_context = """"""
    facts = []
    
    for index, ca_object in enumerate(from_exctractor, start=1):
        claims_list = []
        
        for claim in ca_object.key_claims:
            claim_str = (
                f"  - [{claim.claim_type}] {claim.statement}\n"
                f"    Цитата: \"{claim.quote}\" (Уверенность: {claim.confidence}%)"
            )
            claims_list.append(claim_str)
        
        alter_join_claims = "".join(claims_list[:10])
        claims_text = "".join(claims_list)
        
        source_block = (
            f"### ИСТОЧНИК №{index}\n"
            f"**SUMMARY.Краткая выжимка:** {ca_object.summary}\n"
            f"**TONE.Тон:** {ca_object.tone}\n"
            "**KEY_CLAIMS.Ключевые факты и утверждения:**\n"
            f"{claims_text}\n"
            f"{'-'*40}\n\n"
        )
        for_user = (
            f"###ИСТОЧНИК №{index}\n"
            "ССЫЛКА НА ИСТОЧНИК:\n"
            f"{news[index - 1]['link']}\n\n"
            f"Краткая выжимка:{ca_object.summary}\n"
            "Ключевые факты и утверждения:\n"
            f"{alter_join_claims}"
        )
        facts.append(for_user)
        full_context += source_block
    
    return ("###ФАКТЫ:\n" + full_context, facts)


async def send_action_to_user(message: str, user_id: int):
    data = {
        'message': message,
        'user_id': user_id
    }
    bot_url = SETTINGS.BOT_URL
    
    async with ClientSession() as session:
        async with session.post(url=f'{bot_url}/send_action/', json=data) as _:
            ...


async def send_response(data: dict, path: str):
    bot_url = SETTINGS.BOT_URL
    
    async with ClientSession() as session:
        async with session.post(url=f'{bot_url}/{path}/', json=data) as _:
            ...