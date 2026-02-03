import sys
import functools
import time


from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM
from langchain_ollama import ChatOllama
from langchain_core.output_parsers import PydanticOutputParser
from langgraph.graph import StateGraph, END

from models.models import ResultsOutput, ResponseQuestionOutput, State
from constants.constants import ( 
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    MODEL_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION
    )
from functions.functions import format_snippets, format_snippets, get_news, route_research
from search.search import search


llm = OllamaLLM(model=MODEL_FOR_NEWS_SELECTION)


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

    
@error_invoke_handler
def parse_news(state: State):
    """
    Agent-Parser - это агент, который парсит текст с сайтов
    """
    news_for_sorting = get_news(state.validated_titles.results, state.search_data)
    print('Новсти, которые подходят под вопрос пользователя: \n')
    
    for i in news_for_sorting:
        print(i['snippet'], end=f"{2 * '\n'}")
        
    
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
    graph.invoke({'start_query': 'Ученые выяснили, что сладкое полезно для организма'})