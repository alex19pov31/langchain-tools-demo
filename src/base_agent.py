from langchain_ollama import ChatOllama
from langchain_core.tools import tool, BaseTool
from langchain_core.messages import SystemMessage, BaseMessage, HumanMessage, AIMessage, ToolMessage, ToolCall
from typing import Sequence, List, Optional
from datetime import date
from tools.holiday_calendar import HolidayCalendar, get_holiday_list
from tools.currency import actual_currency_rate, currency_rate
from tools.date import get_current_date, get_day_of_week
from tools.calc import add


tools: List[BaseTool] = [
    get_current_date, # запрос текущей даты
    get_day_of_week,  # запрос текущего дня недели
    currency_rate, # запрос курса валют
    HolidayCalendar(), # запрос ближайшего гос. праздника
    get_holiday_list # запрос списка гос. праздников
]
llm = ChatOllama(
    model="qwen3:1.7b",
    temperature = 0.8,
    reasoning = True # вкл/откл размышления агента, c выключенным работает быстрее, но результат хуже
).bind_tools(tools)

system_promt_str: str = "Ты моя система. Ответь на мой вопрос исходя из доступных для тебя инструментов. Используй цепочки вызовов если необходимо."
system_promt_str += "Сегодня - {fromatted_date}.".format(fromatted_date=date.today().strftime('%Y-%m-%d'))
system_prompt: SystemMessage = SystemMessage(content=system_promt_str)

def get_ai_message(llm: ChatOllama, messages: Sequence[BaseMessage], call_index: int = 1, tool_call_list: list[ToolCall] = []) -> tuple[AIMessage, int, list[str]]:
    result: AIMessage = llm.invoke(messages)

    if not result.tool_calls:
        return result, call_index, tool_call_list

    for call_def in result.tool_calls: # [{'name': 'add', 'args': {'a': 2, 'b': 4}}]
        name: str = call_def.get("name")
        tool: Optional[BaseTool] = [item for item in tools if item.name == name].pop()
        if tool:
            args: dict = call_def.get("args")
            call_result = tool.invoke(args)
            messages.append(ToolMessage(content=call_result, tool_call_id=call_def.get("id")))
            tool_call_list.append("{name} - {args} - {result}".format(name=name, args=args, result=call_result))

    return get_ai_message(llm, messages, call_index+1, tool_call_list)

while (True):
    messages: Sequence[BaseMessage] = [system_prompt]
    user_promt: HumanMessage = HumanMessage(content=input(">>> "))
    messages.append(user_promt)

    tool_call_list: list = []
    result, call_index, tool_call_list = get_ai_message(llm, messages, tool_call_list=[])
    print("\n AI: {response}\n\n Количество вызовов: {call_index}\n\n".format(response=result.content, call_index = call_index))
    print(" Список вызовов:\n\n")
    for tool_call in tool_call_list:
        print("\t {call}\n".format(call=tool_call))