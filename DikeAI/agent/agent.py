import httpx
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from constants.constants import SETTINGS


class Agent:
    
    def __init__(self, agent_name: str, model_name: str, system_prompt: str, pydantic_object, url: str, debug: bool = True, **arguments):
        self.model = model_name
        self.system_prompt = system_prompt
        self.agent_name = agent_name
        self.is_debug = debug
        
        self.llm = ChatOpenAI(model=model_name,
                              base_url=url,
                              api_key=SETTINGS.API_TOKEN, 
                              model_kwargs={"response_format": {"type": "json_object"}},
                              timeout=httpx.Timeout(300.0, read=300.0, connect=60.0),
                              **arguments)
        
        structured_llm = self.llm.with_structured_output(pydantic_object)
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input_data}")
        ])

        self.chain = prompt | structured_llm 

    async def invoke(self, query: dict):
        return await self.chain.ainvoke(query)
        
    def __str__(self):
        return f'<Agent {self.agent_name}>'
    
    def __repr__(self):
        return f'<Agent {self.agent_name}>'