from langchain_community.utilities import SearxSearchWrapper
from constants.constants import BLACKLIST
from functions.functions import concat_sites_names


def search(question: str):

    trusted_sites = []
        
    headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)",
            "Accept": "application/json",
            "Accept-Language": "en-US,en;q=0.9",
    }

    wrapper = SearxSearchWrapper(searx_host='http://localhost:8080', headers=headers, k=20)
    sites = concat_sites_names(trusted_sites=trusted_sites)
    
    
    query = f"{question} {sites} {BLACKLIST}"
    results = wrapper.results(query, categories='general', num_results=20) #engines=['google', 'yandex', 'duckduckgo']
    response_error = results[0].get('Result')
    
    if response_error:
        print(response_error)
        
        return 'Ничего не найдено ;('
    else:
        print(len(results))
        
        return [{'title': i['snippet'], 'link': i['link']} for i in results]