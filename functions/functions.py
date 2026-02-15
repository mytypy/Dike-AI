import logging
import re
import trafilatura
from urllib.parse import urlparse
from random import shuffle
from typing import List, Dict
from models.models import State, Choicer, ContentAnalysis, FinalSummary, Claim
from constants.constants import (
        BLACKLIST,
        BLOCKED_EXTENSIONS,
        CLEAN_WRAP_RE,
        BLACKLIST_SUFFIXES,
        MODEL_FOR_COLLECTING_DATA_FROM_SITES
        )
from constants.prompts import SYSTEM_PROMPT_FOR_SUMMARY
from DrissionPage import ChromiumPage, ChromiumOptions
from agent.agent import Agent
from langchain_text_splitters import RecursiveCharacterTextSplitter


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


def parse_text(sites: List[dict]):
    co = ChromiumOptions()
    co.set_user_data_path('profile')
    page = ChromiumPage(co)

    new_sites = []
    
    try:
        for index, site_data in enumerate(sites):
            link = site_data['link']
            
            page.get(link, timeout=5, retry=1)
            page.scroll.down(500)
            
            content = trafilatura.extract(page.html)

            if content:
                sites[index].update({'text': content})
                new_sites.append(sites[index])
                
    finally:
        page.quit()
    
    return new_sites
    
    
def get_news(choices: List[Choicer], search_news: List[dict]) -> List[dict]:
    news = []
    
    for obj in choices:
        news.append(search_news[obj.id])
        
    return news
    
    
def route_research(state: State):
    error = state.search_data[0].get('Result')
    
    if error:
        return 'retry'
    else:
        return 'ok'


def route_news(state: State):
    downloaded_news = state.news
    
    if len(downloaded_news) > 0:
        return 'ok'
    
    else:
        logging.error("Не удалось скачать ни одной страницы. Пробуем перефразировать запрос.")
        
        return 'retry'
    
def normalize_data_combined(summary: List[str], tones: List[str]) -> str:
    combined_data = []
    
    for index, (text, tone) in enumerate(zip(summary, tones), start=1):
        combined_data.append(f"Часть {index} (Тон: {tone}):\n{text}\n")
    
    return "\n".join(combined_data)
    
    
def make_chunks_and_go_model(agent: Agent, text: str):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=6000,
        chunk_overlap=500,  
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    claims = []
    summary = []
    tones = []
    
    texts = text_splitter.split_text(text)
    
    if len(texts) == 1:
        logging.info('Статья пошла на анализ без чанков')
        result: ContentAnalysis = agent.invoke({'input_data': text})
        
        return result
    
    for index, chunk in enumerate(texts):
        logging.info(f'<make_chunks_and_go_model> итераця с чанком №{index}...')
    
        result: ContentAnalysis = agent.invoke({'input_data': chunk})
        summary.append(result.summary)
        tones.append(result.tone)
        claims.extend(result.key_claims)
    
    summary = normalize_data_combined(summary, tones)
    
    mid_agent = Agent(agent_name='Midlleware summary',
                      model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, 
                      system_prompt=SYSTEM_PROMPT_FOR_SUMMARY, 
                      pydantic_object=FinalSummary)
    
    logging.info('Суммаризуем все данные sumamry | tones')
    
    result: FinalSummary = mid_agent.invoke({
        'input_data': summary
    })
    
    return ContentAnalysis(
        summary=result.summary,
        key_claims=claims,
        tone=result.tone
    )


def union_context_for_expert(from_exctractor: List[ContentAnalysis]) -> tuple[str, list]:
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
        
        claims_text = "".join(claims_list)
        
        source_block = (
            f"### ИСТОЧНИК №{index}\n"
            f"**SUMMARY.Краткая выжимка:** {ca_object.summary}\n"
            f"**TONE.Тон:** {ca_object.tone}\n"
            f"**KEY_CLAIMS.Ключевые факты и утверждения:**\n"
            f"{claims_text}\n"
            f"{'-'*40}\n\n"
        )
        facts.append(source_block)
        full_context += source_block
    
    return ("###ФАКТЫ:\n" + full_context, facts)