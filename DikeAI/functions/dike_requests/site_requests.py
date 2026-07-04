import asyncio
import os
import shutil
import logging
import random
import uuid
from typing import List

import trafilatura
from curl_cffi import AsyncSession
from curl_cffi.requests.impersonate import REAL_TARGET_MAP
from DrissionPage import ChromiumPage, ChromiumOptions
from models.agents_models import SearchData


async def fetch_site_with_curl_cffi(s, site_data: SearchData):
    link = site_data.link
    is_error = False

    try:
        response = await s.get(
            link,
            impersonate=REAL_TARGET_MAP[random.choice(list(REAL_TARGET_MAP))],
            timeout=10
        )
    except Exception as er:
        logging.error(f'Ошибка: {er} у сайта {site_data.link}')
        is_error = True
        
        return (is_error, site_data)

    content = trafilatura.extract(response.text)

    if (not content or len(content) < 200) or ("{" in content[:50] and "}" in content[:50]):
        logging.warning(f"Скипаем статью {site_data.title} — неудачный парсинг")
        is_error = True
    else:
        site_data.text = content
        
    return (is_error, site_data)


def drission_page_parsing(site_data: list[SearchData]):
    session_id = str(uuid.uuid4())[:8]
    random_port = random.randint(10000, 20000)
    
    profile_path = f'/tmp/drission_profile_{session_id}'
    
    if os.path.exists(profile_path):
        shutil.rmtree(profile_path, ignore_errors=True)

    co = ChromiumOptions()
    co.set_browser_path('/usr/bin/chromium')
    co.set_user_data_path(profile_path)
    co.set_local_port(random_port)
    
    co.headless(True)
    co.set_argument('--no-sandbox')
    co.set_argument('--disable-dev-shm-usage')
    co.set_argument('--disable-gpu')

    try:
        page = ChromiumPage(co)
    except Exception as er:
        logging.error(f'Упал DrissionPage {er}')
        
        return []

    new_sites = []
    
    try:
        for site_data_obj in site_data:
            link = site_data_obj.link
            
            page.get(link, timeout=5, retry=1)
            page.scroll.down(500)
            
            content = trafilatura.extract(page.html)
            
            if (not content or len(content) < 200) or ("{" in content[:50] and "}" in content[:50]):
                logging.warning(f"Скипаем статью {site_data_obj.link} — неудачный парсинг")
                continue
            else:
                site_data_obj.text = content
                new_sites.append(site_data_obj)
                
    finally:
        page.quit()
        
        if os.path.exists(profile_path):
            shutil.rmtree(profile_path, ignore_errors=True)
    
    return new_sites
    
    
async def parse_text(sites: List[SearchData]):
    async with AsyncSession() as s:
        tasks = [
            fetch_site_with_curl_cffi(s, site_data)
            for site_data in sites
        ]
        
        results = await asyncio.gather(*tasks)
        
    code_200 = [r[-1] for r in results if not r[0]]
    code_400 = [r[-1] for r in results if r[0]]

    drission_result = []
    ln_code200 = len(code_200)
    ln_code400 = len(code_400)
    total = ln_code200 + ln_code400
    
    if total == 0:
        logging.info('Есть необработанные сайты. Включаем drission page')
        drission_result = await asyncio.to_thread(drission_page_parsing, code_400)
        
        return code_200 + drission_result
    
    ratio = ln_code400 / total
    
    
    if ratio > 0.5:
        logging.info('Есть необработанные сайты. Включаем drission page')
        drission_result = await asyncio.to_thread(drission_page_parsing, code_400)
    
    return code_200 + drission_result
