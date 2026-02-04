import re
import trafilatura
from urllib.parse import urlparse
from random import shuffle
from typing import List
from models.models import State, Choicer
from constants.constants import BLACKLIST, BLOCKED_EXTENSIONS
from DrissionPage import ChromiumPage


def concat_sites_names(trusted_sites: List):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')


CLEAN_WRAP_RE = re.compile(r'^[<\("]*|[>\)"\.,!?;:]*$')


def normalize_url(raw: str) -> str:
    if not raw:
        return ""
    
    s = raw.strip()
    s = CLEAN_WRAP_RE.sub("", s)
    
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://', s):
        s = "http://" + s
        
    return s

def get_clean_hostname(netloc: str) -> str:
    """Удаляет порт и приводит к нижнему регистру."""
    
    if not netloc:
        return ""

    if ']' in netloc:
        return netloc.lower() 
    return netloc.split(':')[0].lower()


def is_blacklisted(url: str) -> bool:
    if not url:
        return True

    norm = normalize_url(url)
    try:
        parsed = urlparse(norm)
    except ValueError:
        return True 

    hostname = get_clean_hostname(parsed.netloc)
    
    if not hostname:
        return False

    if hostname.startswith("www."):
        hostname = hostname[4:]

    if hostname in BLACKLIST:
        return True

    parts = hostname.split('.')
    
    for i in range(1, len(parts) - 1):
        parent = ".".join(parts[i:])
        if parent in BLACKLIST:
            return True

    return False


def has_blocked_extension(url: str) -> bool:
    if not url:
        return True
    
    norm = normalize_url(url)
    parsed = urlparse(norm)
    path = parsed.path.lower()
    

    return any(path.endswith(ext) for ext in BLOCKED_EXTENSIONS)


def blacklist_filter(results: List[dict]) -> List[dict]:
    clean = []
    
    for obj in results:
        link = obj.get("link")
        
        if not link:
            continue
            
        if has_blocked_extension(link):
            continue
            
        if is_blacklisted(link):
            continue
        
        clean.append(obj)
        
    shuffle(clean)
    print(f'Клин отработал: осталось {len(clean)} из {len(results)}')
    
    return clean


def parse_text(sites: List[dict]):
    page = ChromiumPage()

    try:
        for index, site_data in enumerate(sites):
            link = site_data['link']
            
            page.get(link, timeout=5, retry=1)
            
            content = trafilatura.extract(page.html)

            if content:
                sites[index].update({'text': content})
            else:
                sites[index].update({'text': 'Неудалось получить данные'})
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