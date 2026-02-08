import logging
import re
import trafilatura
from urllib.parse import urlparse
from random import shuffle
from typing import List, Dict
from models.models import State, Choicer
from constants.constants import BLACKLIST, BLOCKED_EXTENSIONS
from DrissionPage import ChromiumPage


def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')


BLACKLIST_SUFFIXES = tuple("." + domain for domain in BLACKLIST)

BLOCKED_EXTENSIONS = ('.exe', '.zip', '.rar', '.pdf', '.docx') 

CLEAN_WRAP_RE = re.compile(r'^[<\("]*|[>\)"\.,!?;:]*$')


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
    page = ChromiumPage()
    new_sites = []
    
    try:
        for index, site_data in enumerate(sites):
            link = site_data['link']
            
            page.get(link, timeout=5, retry=1)
            
            content = trafilatura.extract(page.html)

            if content:
                sites[index].update({'text': content})
                new_sites.append(sites[index])
                
    finally:
        page.quit()
    
    return sites
    
    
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
    news = state.news
    
    if news:
        return 'ok'
    
    logging.error('Неудалось спарсить новости. Пробуем еще раз')
    return 'retry'