import httpx
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from constants.constants import SETTINGS


class Agent:
    
    def __init__(self, agent_name: str, model_name: str, system_prompt: str, pydantic_object, debug: bool = True, **arguments):
        self.model = model_name
        self.system_prompt = system_prompt
        self.agent_name = agent_name
        self.is_debug = debug
        
        self.llm = ChatOpenAI(model=model_name,
                              base_url=SETTINGS.LLM_URL,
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
        # self.parser = PydanticOutputParser(pydantic_object=pydantic_object)
        # self.prompt_template = ChatPromptTemplate.from_messages([
        #     (
        #         "system", 
        #         "{system_prompt}\n\n### ФОРМАТ ОТВЕТА (JSON):\n{format_instructions}"
        #     ),
        #     (
        #         "human", 
        #         "{input_data}"
        #     )
        # ]).partial(
        #     format_instructions=self.parser.get_format_instructions(),
        #     system_prompt=system_prompt
        # )

        # self.chain = self.prompt_template | self.llm | self.parser

    async def invoke(self, query: dict):
        return await self.chain.ainvoke(query)
        
    def __str__(self):
        return f'<Agent {self.agent_name}>'
    
    def __repr__(self):
        return f'<Agent {self.agent_name}>'