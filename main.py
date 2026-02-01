from langchain_community.utilities import SearxSearchWrapper
from langchain_community.tools import DuckDuckGoSearchResults


trusted_sites = [

]
    
headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)",
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9",
}

sites = ' OR '.join(f'site:{i}' for i in trusted_sites) or ''
# print(sites)

wrapper = SearxSearchWrapper(searx_host='http://localhost:8080', headers=headers)

query = f"Вред слдкого для организма {sites}"
results = wrapper.results(query, num_results=10, engines=['google', 'yandex', 'duckduckgo'])

for i in results:
    print(i, end=f'{'\n'*2}')