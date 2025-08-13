from langchain_core.tools import tool, Tool
from datetime import date
from typing import Any, Optional

def _current_date(*args: Any) -> date:
    return date.today()

@tool
def get_current_date() -> date:
    """Возвращает текущую дату"""
    return _current_date()

get_current_date_alt = Tool("Текущая дата", func=_current_date, description="Возвращает текущую дату")

@tool 
def get_day_of_week(user_date: Optional[date] = None) -> str:
    """Возвращает день недели от указанной даты или текущий день недели если дата не указана"""
    if not user_date:
        user_date = date.today()
        
    week_day_list: list[str] = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]
    return week_day_list[user_date.weekday()]