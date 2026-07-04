import re
import logging
from urllib.parse import urlparse
from random import shuffle
from typing import List, Dict
from constants.constants import BLACKLIST, BLACKLIST_SUFFIXES, BLOCKED_EXTENSIONS
from models.agents_models import SearchData


def normalize_url(raw: str) -> str:
    """Очищает URL от мусора по краям и добавляет схему, если её нет"""
    
    if not raw:
        return ""
    
    # strip работает быстрее регулярки и надежно убирает скобки, пунктуацию и пробелы по краям
    s = raw.strip('<()">.,!?;: \t\n\r')
    
    # Если URL начинается с //, добавляем только схему (иначе urlparse сломается об http:////)
    if s.startswith('//'):
        s = 'http:' + s
    # Если схемы нет вообще, добавляем http://
    elif not re.match(r'^[a-zA-Z][a-zA-Z0-9+\-.]*://', s):
        s = "http://" + s
        
    return s


def is_blacklisted(url: str) -> bool:
    """
    Проверяет, находится ли домен URL в черном списке.
    Работает для поддоменов автоматически.
    """
    
    if not url:
        return True

    norm_url = normalize_url(url)
    
    try:
        parsed = urlparse(norm_url)
    except ValueError:
        return True

    # parsed.hostname автоматически приводит к нижнему регистру и удаляет порты (:80)
    hostname = parsed.hostname
    
    if not hostname:
        return False

    # Удаляем точку на конце, если это FQDN (например, youtube.com. -> youtube.com)
    hostname = hostname.rstrip('.')

    # 1. Проверка на точное совпадение (youtube.com)
    if hostname in BLACKLIST:
        return True
    
    # 2. Проверка на поддомены (www.youtube.com заканчивается на .youtube.com)
    if hostname.endswith(BLACKLIST_SUFFIXES):
        return True

    return False


def has_blocked_extension(url: str) -> bool:
    """Проверяет расширение файла в пути URL"""
    
    if not url:
        return False
    
    norm = normalize_url(url)
    try:
        parsed = urlparse(norm)
    except ValueError:
        return False
        
    # Убираем слеши на конце пути, чтобы ловить хитрые ссылки вида file.pdf/
    path = parsed.path.lower().rstrip('/')
    
    return path.endswith(BLOCKED_EXTENSIONS)


def blacklist_filter(results: List[SearchData], shuffle_results: bool = True) -> List[Dict]:
    """
    Фильтрует список словарей, удаляя те, у которых 'link' в черном списке
    """
    clean = []
    
    for obj in results:
        link = obj.link
        
        if not link or has_blocked_extension(link) or is_blacklisted(link):
            continue
        
        clean.append(obj)
    
    if shuffle_results:
        shuffle(clean)
        
    logging.info(f'Фильтр отработал: осталось {len(clean)} из {len(results)}')
    
    return clean