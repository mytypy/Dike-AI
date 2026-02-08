import functools
import time
from typing import List


from langgraph.graph import StateGraph, END
from models.models import ContentAnalysis, Claim, ResultsOutput, ResponseQuestionOutput, State, ContentAnalysis
from constants.constants import ( 
    MODEL_FOR_PROMPT_ENGINEERING,
    MODEL_FOR_NEWS_SELECTION,
    MODEL_FOR_COLLECTING_DATA_FROM_SITES,
    MODEL_FOR_EXPERTING,
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
    SYSTEM_PROMPT_EXCTRACTOR,
    )
from functions.functions import format_snippets, format_snippets, get_news, route_research, parse_text, route_news
from search.search import search
from agent.agent import Agent


def error_invoke_handler(func):
    
    @functools.wraps(func)
    def wrapper(state: State):
        while True:
            try:
                result = func(state)
            except Exception as er:
                print(f'<{func.__name__}> Ошибка {er}... Пробуем спросить модель еще раз')
                time.sleep(1)
            else:
                return result

    return wrapper

    
def parse_news(state: State):
    """
    Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []

    
    agent = Agent(agent_name='Parser', model_name=MODEL_FOR_COLLECTING_DATA_FROM_SITES, system_prompt=SYSTEM_PROMPT_EXCTRACTOR,
                  input_variables=['text'],
                  pydantic_object=ContentAnalysis
                  )
    
    print(f'{agent} начал свою работу')
    for i in state.news:
        text = i['text']
        
        if not text or len(text) < 200:
            print(f"Скипаем статью {i['title']} — слишком короткий текст")
            continue
            
        elif "{" in text[:50] and "}" in text[:50]:
            print(f"Скипаем статью {i['title']} — похоже на код")
            continue
        
        print(f'Ищем нужные нам данные в статье: {i['title']}')
        try:
            result: ContentAnalysis = agent.invoke({
                # "text": text[:round(len(text) / 2)]
                "text": text[:6000]
            })
        except Exception as er:
            print(f'Получили ошибку на статье: {i['title']}...{er}. Пробуем еще раз...')
            
            counter = 1
            max_retries = 3
            
            while counter <= max_retries:
                try:
                    print(f'Попытка №{counter}...')
                    result: ContentAnalysis = agent.invoke({"text": text[:6000]})
                    
                    if result:
                        break
                    
                except Exception as er:
                    counter += 1
                    print(f'Ошибка парсинга (попытка {counter-1}): {er}')
            
            else:
                print(f"Не удалось распарсить статью {i['title']} после {max_retries} попыток. Пропускаем.")
                continue
        else:
            from_exctraction.append(result)
    
    return {'from_parse_news': state.news, 'from_exctractor': from_exctraction}


def site_parser(state: State):
    print('Парсим текст новостей')
    news_for_sorting = get_news(state.validated_titles.results, state.search_data)
    news = parse_text(news_for_sorting)
    
    return {'news': news}


@error_invoke_handler 
def news_selection(state: State):
    """
    News expert - это агент, который отбирает новости под вопрос пользователя
    """
    agent = Agent(agent_name='News expert', model_name=MODEL_FOR_NEWS_SELECTION, system_prompt=SYSTEM_PROMPT_FOR_NEWS_SELECTION,
                  input_variables=['query', 'snippets'],
                  pydantic_object=ResultsOutput
                  )
            
    result: ResultsOutput = agent.invoke({
        "query": state.query,
        "snippets": format_snippets(state.search_data)
    })
    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    print(f'{agent} отработал: осталось {len(result.results)} новостей из {len(state.search_data)}')
    
    return {'validated_titles': result}


@error_invoke_handler
def genertae_valid_question(state: State):
    """
    Prompt engineer - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    if state.start_query and state.query:
        query = state.query
    else:
        query = state.start_query
        
    agent = Agent(agent_name='Prompt engineer', model_name=MODEL_FOR_PROMPT_ENGINEERING, system_prompt=SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
                  input_variables=['query'],
                  pydantic_object=ResponseQuestionOutput
                  )

    print(f'{agent} получил на вход: {query}')

    result: ResponseQuestionOutput = agent.invoke({
        "query": query,
    })
    
    result.response = result.response.capitalize()
    print(f'Получили ответ от {agent}: {result}')
    
    return {'query': result}


builder = StateGraph(State)
builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("parse_news", parse_news)
builder.add_node("search", search)
builder.add_node("site_parser", site_parser)
builder.set_entry_point('generate_question')

builder.add_edge("generate_question", "search")
builder.add_edge("generate_news_selection", "site_parser")
builder.add_edge("site_parser", "parse_news")
builder.add_edge('parse_news', END)
builder.add_conditional_edges(
    'search',
    route_research,
    {
    'ok': 'generate_news_selection', 
    'retry': 'generate_question'
    }
)

builder.add_conditional_edges(
    'site_parser',
    route_news,
    {
        'ok': 'parse_news',
        'retry': 'site_parser'
    }
)


graph = builder.compile()
graph_png = graph.get_graph(xray=True)
png_bytes = graph_png.draw_mermaid_png()

with open("agent.png", "wb") as f:
    f.write(png_bytes)


if __name__ == '__main__':
    start_query = '''
Женатые люди зарабатывают на 75% больше холостых — исследование

Их профессиональная эффективность выше, как и вероятность карьерного роста. Причина кроется в эффекте «добросовестного партнера»: стабильные и поддерживающие отношения формируют среду, в которой человек может полностью реализовать себя и достичь большей продуктивности.
'''
    
    final_state = graph.invoke({'start_query': start_query})
    
    for index, ca_object in enumerate(final_state['from_exctractor'], start=1):
        ca_object: ContentAnalysis = ca_object
        keys_claims: List[Claim] = ca_object.key_claims
        keys_str = ' '.join([f'Четкое утверждение: {i.statement}\nТочная цитата из текста: {i.quote}\nТип удтверждения: {i.claim_type}\nНасколько уверенно автор заявляет это: {i.confidence}%\n' for i in keys_claims])
        
        print(f"""
Сайт №{index}:
Краткая выжимка: {ca_object.summary}
Общий тон статьи: {ca_object.tone}

{keys_str}
\n\n
""")