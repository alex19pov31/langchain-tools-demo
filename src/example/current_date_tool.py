from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from datetime import date

@tool
def get_current_date() -> date:
    """Возвращает текущую дату"""
    return date.today()

llm = ChatOllama(model="qwen3:1.7b", temperature=0.8, reasoning=False)
graph = create_react_agent(llm, tools=[get_current_date])

user_message: str = "Привет! Какая сейчас дата?"
for step in graph.stream({"messages": [user_message]}, stream_mode="values", config={}):
    step["messages"][-1].pretty_print()
