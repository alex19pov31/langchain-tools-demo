from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import BaseMessage, HumanMessage
from typing import Sequence
from datetime import date
from openapi_client_gen import OpenAPIClientGenerator
import os
from dotenv import load_dotenv

load_dotenv()

headers: dict[str,str] = {"Authorization": os.getenv("AUTH")}
spec_path: str = os.getenv("SPEC_PATH", "")
base_url: str = os.getenv("BASE_URL", "")

client = OpenAPIClientGenerator.from_file(spec_path, base_url, headers=headers)
function_list = client.get_all_functions()
llm = ChatOllama(model="qwen3:1.7b", temperature=0.8, reasoning=True)

system_promt_str: str = "Ты моя система. Ответь на мой вопрос исходя из доступных для тебя инструментов."
system_promt_str += "Сегодня - {fromatted_date}.".format(fromatted_date=date.today().strftime('%Y-%m-%d'))
graph = create_react_agent(llm, tools=client.get_all_tools(), prompt=system_promt_str)

messages: Sequence[BaseMessage] = []
while (True):
    user_promt: HumanMessage = HumanMessage(content=input(">>> "))
    
    messages.append(user_promt)
    for step in graph.stream({"messages": messages}, stream_mode="values", config={}):
        step["messages"][-1].pretty_print()