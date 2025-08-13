from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from datetime import date
from typing import Optional

@tool
def get_day_of_week() -> str:
    """Возвращает текущий день недели"""
    week_day_list: list[str] = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
    return week_day_list[date.today().weekday()]

llm = ChatOllama(model="qwen3:1.7b", temperature=0.8, reasoning=True)
graph = create_react_agent(llm, tools=[get_day_of_week])

user_message: str = "Привет! Какой сейчас день недели?"
for step in graph.stream({"messages": [user_message]}, stream_mode="values", config={}):
    step["messages"][-1].pretty_print()
