from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_community.agent_toolkits import OpenAPIToolkit
from langchain_community.tools.json.tool import JsonSpec
from langchain_community.utilities.requests import RequestsWrapper
from typing import Sequence
from datetime import date
import yaml
import os

with open("openapi.yaml") as f:
    data = yaml.load(f, Loader=yaml.FullLoader)
json_spec = JsonSpec(dict_=data, max_value_length=4000)

llm = ChatOllama(model="qwen3:1.7b", temperature=0.8, reasoning=True)
headers = {"Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}"}
openai_requests_wrapper = RequestsWrapper(headers=headers)
openapi_toolkit = OpenAPIToolkit.from_llm(
    llm, json_spec, openai_requests_wrapper, verbose=True, allow_dangerous_requests=True
)

tools = openapi_toolkit.get_tools()


system_promt_str: str = "Ты моя система. Ответь на мой вопрос исходя из доступных для тебя инструментов."
system_promt_str += "Сегодня - {fromatted_date}.".format(fromatted_date=date.today().strftime('%Y-%m-%d'))
graph = create_react_agent(llm, tools=tools, prompt=system_promt_str)

messages: Sequence[BaseMessage] = []
while (True):
    user_promt: HumanMessage = HumanMessage(content=input(">>> "))
    
    messages.append(user_promt)
    for step in graph.stream({"messages": messages}, stream_mode="values", config={}):
        step["messages"][-1].pretty_print()