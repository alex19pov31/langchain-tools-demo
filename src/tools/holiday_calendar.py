from langchain_core.tools import BaseTool, tool
from langchain_core.tools.base import ArgsSchema
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional
from langchain_core.callbacks import AsyncCallbackManagerForToolRun, CallbackManagerForToolRun
from tools.repo.holiday_repo import holiday_repo

@tool
def get_holiday_list() -> str:
    """Возвращает список государственных праздников в формате: дата - название праздника"""
    return "\n".join(["{d} - {t}".format(d=d.strftime("%Y-%m-%d"), t=t) for d, t in holiday_repo.get_calendar_list(date.today().year).items()])

class HolidayCalendarInput(BaseModel):
    user_date: Optional[date] = Field(None, description="Переданная пользователем дата, может быть не указана")

class HolidayCalendar(BaseTool):
    name: str = "Календарь государственных праздников"
    description: str = "Показывает информацию по ближайшему государственному празднику"
    args_schema: Optional[ArgsSchema] = HolidayCalendarInput
    return_direct: bool = True

    async def _arun(self, user_date: Optional[date] = None, run_manager: Optional[AsyncCallbackManagerForToolRun] = None):
        """Асинхронный запуск инструмента"""

        return self._run(user_date, run_manager=run_manager.get_sync())

    def _run(self, user_date: Optional[date] = None, run_manager: Optional[CallbackManagerForToolRun] = None) -> str:
        """Запуск инструмента"""
        
        if not user_date:
            user_date = date.today()
        return holiday_repo.find_holiday(user_date)
