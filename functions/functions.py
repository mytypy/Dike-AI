from typing import List
from models.models import State, Choicer


def concat_sites_names(trusted_sites: list):
    return ' OR '.join(f'site:{i}' for i in trusted_sites) or ''


def format_snippets(data: List[dict]):
    return "\n".join(f"{index}. {value['snippet'].title()}" for index, value in enumerate(data)).replace('...', '')


def get_news(choices: List[Choicer], search_news: List[dict]):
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