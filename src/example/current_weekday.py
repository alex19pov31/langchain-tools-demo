from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

llm = ChatOllama(model="qwen3:1.7b", temperature=0.8, reasoning=True)
graph = create_react_agent(llm, tools=[])

user_message: str = "Привет! Какой сейчас день недели?"
for step in graph.stream({"messages": [user_message]}, stream_mode="values", config={}):
    step["messages"][-1].pretty_print()
