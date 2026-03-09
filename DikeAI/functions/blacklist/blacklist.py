import re
import logging

from urllib.parse import urlparse
from random import shuffle
from typing import List, Dict
from constants.constants import (
        BLACKLIST,
        BLOCKED_EXTENSIONS,
        CLEAN_WRAP_RE,
        BLACKLIST_SUFFIXES
)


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