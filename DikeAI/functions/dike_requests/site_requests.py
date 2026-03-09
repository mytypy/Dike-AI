import asyncio
import logging
import random
from typing import List
import trafilatura
from curl_cffi import AsyncSession
from curl_cffi.requests.impersonate import REAL_TARGET_MAP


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