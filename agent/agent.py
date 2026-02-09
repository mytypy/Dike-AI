from typing import List
from langchain_ollama.llms import OllamaLLM
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate


class Agent:
    
    def __init__(self, agent_name: str, model_name: str, system_prompt: str, input_variables: List[str], pydantic_object, debug: bool = True):
        self.model = model_name
        self.system_prompt = system_prompt
        self.input_var = input_variables
        self.pydantic_object = pydantic_object
        self.agent_name = agent_name
        self.llm = OllamaLLM(model=model_name, format='json', temperature=0, num_ctx=8192 )
        self.is_debug = debug

            
    def invoke(self, query):
        parser = PydanticOutputParser(pydantic_object=self.pydantic_object)
    
        prompt = PromptTemplate(
            template=self.system_prompt, 
            input_variables=self.input_var,
            partial_variables={'format_instructions': parser.get_format_instructions()}
        )

        chain = prompt | self.llm | parser
        result = chain.invoke(query)
        
        return result
    
    def __str__(self):
        return f'<Agent {self.agent_name}>'
    
    def __repr__(self):
        return f'<Agent {self.agent_name}>'