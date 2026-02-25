# from langchain_ollama.llms import OllamaLLM
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate


class Agent:
    
    def __init__(self, agent_name: str, model_name: str, system_prompt: str, pydantic_object, debug: bool = True):
        self.model = model_name
        self.system_prompt = system_prompt
        self.agent_name = agent_name
        self.is_debug = debug
        
        
        self.llm = ChatOpenAI(model=model_name, temperature=0, base_url='http://ollama:11434/v1', api_key='asda', 
                              model_kwargs={
        "response_format": {"type": "json_object"}
    })
                            
        self.parser = PydanticOutputParser(pydantic_object=pydantic_object)
        self.prompt_template = ChatPromptTemplate.from_messages([
            (
                "system", 
                "{system_prompt}\n\n### ФОРМАТ ОТВЕТА (JSON):\n{format_instructions}"
            ),
            (
                "human", 
                "{input_data}"
            )
        ]).partial(
            format_instructions=self.parser.get_format_instructions(),
            system_prompt=system_prompt
        )

        self.chain = self.prompt_template | self.llm | self.parser

    async def invoke(self, query: dict):
        return await self.chain.ainvoke(query)
        
    def __str__(self):
        return f'<Agent {self.agent_name}>'
    
    def __repr__(self):
        return f'<Agent {self.agent_name}>'