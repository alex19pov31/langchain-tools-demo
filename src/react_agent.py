from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.tools import BaseTool
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.prebuilt import create_react_agent
from typing import List, Sequence
from tools.holiday_calendar import HolidayCalendar, get_holiday_list
from tools.currency import actual_currency_rate, currency_rate
from tools.date import get_current_date, get_day_of_week
from tools.calc import add
from datetime import date

memory = MemorySaver()
llm = ChatOllama(
    model="qwen3:1.7b",
    temperature = 0.8,
    reasoning=True # вкл/откл размышления агента, c выключенным работает быстрее, но результат хуже
)

tools: List[BaseTool] = [
    get_current_date, # запрос текущей даты
    get_day_of_week,  # запрос текущего дня недели
    currency_rate, # запрос курса валют
    HolidayCalendar(), # запрос ближайшего гос. праздника
    get_holiday_list # запрос списка гос. праздников
]

system_promt_str: str = "Ты моя система. Ответь на мой вопрос исходя из доступных для тебя инструментов. Используй цепочки вызовов если необходимо."
system_promt_str += "Сегодня - {fromatted_date}.".format(fromatted_date=date.today().strftime('%Y-%m-%d'))

graph = create_react_agent(
    llm, 
    tools, 
    checkpointer=memory,
    prompt=system_promt_str,
)

config = {"configurable": {"thread_id": "abc123"}}

messages: Sequence[BaseMessage] = []
while (True):
    user_promt: HumanMessage = HumanMessage(content=input(">>> "))
    
    messages.append(user_promt)
    for step in graph.stream({"messages": messages}, stream_mode="values", config=config):
        step["messages"][-1].pretty_print()