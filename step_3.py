import functools
import time
from typing import List


from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM
from langchain_core.output_parsers import PydanticOutputParser
from langgraph.graph import StateGraph, END

from models.models import ContentAnalysis, Claim, ResultsOutput, ResponseQuestionOutput, State, ContentAnalysis
from constants.constants import ( 
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    MODEL_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION,
    SYSTEM_PROMPT_EXCTRACTOR
    )
from functions.functions import format_snippets, format_snippets, get_news, route_research, parse_text
from search.search import search


llm = OllamaLLM(model=MODEL_FOR_NEWS_SELECTION, format='json', temperature=0)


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
    Agent-Parser - это агент, который парсит текст с сайтов
    """
    from_exctraction = []
    news_for_sorting = get_news(state.validated_titles.results, state.search_data)
    news = parse_text(news_for_sorting)
    
    for i in news_for_sorting:
        print(i['title'] + '\n' +i['link'], end=f"{2 * '\n'}")
    
    
    parser = PydanticOutputParser(pydantic_object=ContentAnalysis)
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT_EXCTRACTOR, 
        input_variables=['text'],
        partial_variables={'format_instructions': parser.get_format_instructions()}
    )

    chain = prompt | llm | parser
    
    
    for i in news:
        text = i['text']
        if not text or len(text) < 200:
            print(f"Скипаем статью {i['title']} — слишком короткий текст.")
            continue
            
        elif "{" in text[:50] and "}" in text[:50]: # Похоже на JSON/JS в начале
            print(f"Скипаем статью {i['title']} — похоже на код.")
            continue
        
        print(f'Ищем нужные нам данные в статье: {i['title']}')
        try:
            result: ContentAnalysis = chain.invoke({
                "text": text[:round(len(text) / 2)]
            })
        except Exception as er:
            print(f'Получили ошибку на статье: {i['title']}...{er}. Пробуем еще раз...')
            counter = 1
            while True:
                try:
                    print(f'Попытка №{counter}...')
                    result: ContentAnalysis = chain.invoke({
                    "text": text[:round(len(text) / 2)]
                })
                    if result:
                        break
                except Exception as er:
                    counter += 1
                    print('Ошибка париснга')
        else:
            from_exctraction.append(result)
    
    return {'from_parse_news': news, 'from_exctractor': from_exctraction}
    
    
@error_invoke_handler 
def news_selection(state: State):
    """
    Agent-selection - это агент, который отбирает новости под вопрос пользователя
    """
    parser = PydanticOutputParser(pydantic_object=ResultsOutput)
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT_FOR_NEWS_SELECTION, 
        input_variables=['query', 'snippets'],
        partial_variables={'format_instructions': parser.get_format_instructions()}
    )

    chain = prompt | llm | parser
    
            
    result: ResultsOutput = chain.invoke({
        "query": state.query,
        "snippets": format_snippets(state.search_data)
    })
    result.results = list(filter(lambda x: x.relevant, sorted(result.results, key=lambda x: x.score, reverse=True)))
    
    print(f'news_selection отработал: осталось {len(result.results)} новостей из {len(state.search_data)}')
    return {'validated_titles': result}


@error_invoke_handler
def genertae_valid_question(state: State):
    """
    Agent-Formulator - это агент, который переформулировывает вопрос пользователя под поисковик
    """
    if state.start_query and state.query:
        query = state.query
    else:
        query = state.start_query
    
    print(f'Получили на вход вопрос: {query}')
            
    parser = PydanticOutputParser(pydantic_object=ResponseQuestionOutput)
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT_FOR_GENERATE_QUESTION, 
        input_variables=['query'],
        partial_variables={'format_instructions': parser.get_format_instructions()}
    )

    chain = prompt | llm | parser

    result: ResponseQuestionOutput = chain.invoke({
        "query": query,
    })
    
    result.response = result.response.capitalize()
    print(f'Получили ответ от genertae_valid_question: {result}')
    
    return {'query': result}


builder = StateGraph(State)
builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("parse_news", parse_news)
builder.add_node("search", search)
builder.set_entry_point('generate_question')

builder.add_edge("generate_question", "search")
builder.add_edge("generate_news_selection", "parse_news")
builder.add_edge('parse_news', END)
builder.add_conditional_edges(
    'search',
    route_research,
    {
    'ok': 'generate_news_selection', 
    'retry': 'generate_question'
    }
)


graph = builder.compile()
graph_png = graph.get_graph(xray=True)
png_bytes = graph_png.draw_mermaid_png()

with open("agent.png", "wb") as f:
    f.write(png_bytes)


if __name__ == '__main__':
    start_query = '''
Мозг человека начинает стареть уже в 36–39 лет, рассказали в РАН

До этого возраста люди могут активно создавать новые идеи, а потом просто живут с тем багажом, который есть.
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