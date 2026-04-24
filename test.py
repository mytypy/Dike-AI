import logging
import asyncio
import random


from real_headers import real_headers
from langchain_community.utilities import SearxSearchWrapper



async def search(query: str):
    headers = real_headers()
    
    wrapper = SearxSearchWrapper(searx_host=f'http://localhost:8080', headers=headers, k=10)
    
    results = await asyncio.to_thread(wrapper.results, query=query, num_results=10)
    for i in results:
        print(f"""
Заголовок статьи: {i['title']}              
              
Краткое содержание статьи:
{i['snippet']}

Ссылка на источник: {i['link']}
Категория поиска: {i['category']}
Источник: {i['engines']}
{"*" * 50}
""")
    

if __name__ == '__main__':
    asyncio.run(search('Неделя науки 2026 чувашский государственный университет безопасное по'))