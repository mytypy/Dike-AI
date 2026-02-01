import functools
import time

from langchain_core.prompts import PromptTemplate
from langchain_ollama.llms import OllamaLLM
from langchain_core.output_parsers import PydanticOutputParser
from langgraph.graph import StateGraph, START, END

from models.models import ResultsOutput, ResponseQuestionOutput, State
from constants.constants import ( 
    SYSTEM_PROMPT_FOR_NEWS_SELECTION,
    MODEL_FOR_NEWS_SELECTION,
    SYSTEM_PROMPT_FOR_GENERATE_QUESTION
    )
from functions.functions import format_titles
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
def sort_news(state: State):
    ...
    
    
@error_invoke_handler 
def news_selection(state: State):
    parser = PydanticOutputParser(pydantic_object=ResultsOutput)
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT_FOR_NEWS_SELECTION, 
        input_variables=['query', 'titles'],
        partial_variables={'format_instructions': parser.get_format_instructions()}
    )

    chain = prompt | llm | parser
    
            
    result: ResultsOutput = chain.invoke({
        "query": state['query'],
        "titles": format_titles(state['titles'])
    })
    result.results = filter(lambda x: x.score >= 0.6, sorted(result.results, key=lambda x: x.score, reverse=True))
    
    return result


@error_invoke_handler
def genertae_valid_question(state: State):
    parser = PydanticOutputParser(pydantic_object=ResponseQuestionOutput)
    
    prompt = PromptTemplate(
        template=SYSTEM_PROMPT_FOR_GENERATE_QUESTION, 
        input_variables=['query'],
        partial_variables={'format_instructions': parser.get_format_instructions()}
    )

    chain = prompt | llm | parser

    result: ResponseQuestionOutput = chain.invoke({
        "query": state['query'],
    })
    
    return result


builder = StateGraph(State)
builder.add_node("generate_question", genertae_valid_question)
builder.add_node("generate_news_selection", news_selection)
builder.add_node("sort_news", sort_news)
builder.add_node("search", search)

builder.add_edge(START, "generate_question")
builder.add_edge("generate_question", "search")
builder.add_edge("search", "generate_news_selection")
builder.add_edge("generate_news_selection", "sort_news")


graph = builder.compile()
graph_png = graph.get_graph(xray=True)
png_bytes = graph_png.draw_mermaid_png()

with open("agent.png", "wb") as f:
    f.write(png_bytes)