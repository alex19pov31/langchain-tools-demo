from datetime import date, datetime
from requests import get, Response
from xml.etree import ElementTree

class HolidayCalendarRepository():
    __calendar_url: str = "https://xmlcalendar.ru/data/ru/{year}/calendar.xml"
    __calendar_list: dict[int, dict[date, str]] = {}

    def find_holiday(self, user_date: date) -> str:
        calendar_list: dict[date, str] = self.get_calendar_list(user_date.year)
        if not calendar_list:
            return "Календарь молчит"
        
        default_holiday: str = "" 
        for d, title in calendar_list.items():
            if d >= user_date:
                return "{title} {d}".format(title=title, d=d)
            
            if not default_holiday:
                default_holiday = "{title} {d}".format(title=title, d=d.replace(year=d.year+1))
        
        if default_holiday:
            return default_holiday
        
        return "Праздник не найден"
    
    def get_calendar_list(self, year: int) -> dict[date, str]:
        if self.__calendar_list.get(year):
            return self.__calendar_list.get(year)
        
        resp: Response = get(self.__calendar_url.format(year=year))
        if resp.status_code != 200:
            return {}

        data: str = str(resp.content, encoding="utf-8")
        root = ElementTree.fromstring(data)
        
        holiday_name_list: dict[int, str] = {}
        for holiday in root.find("holidays").findall("holiday"):
            index: int = int(holiday.get("id", "0"))
            if not index:
                continue
            
            title: str = holiday.get("title")
            if title:
                holiday_name_list[index] = title

        calendar_list: dict[date, str] = {}
        for d in root.find("days").findall("day"):
            holiday_index: int = int(d.get("h", "0"))
            holiday_title: str = holiday_name_list.get(holiday_index)
            if not holiday_title:
                continue

            holiday_date_str: str = d.get("d", "")
            if not holiday_date_str:
                continue

            holiday_date: date = datetime.strptime("{hds}.{year}".format(hds=holiday_date_str, year=year), "%m.%d.%Y").date()
            calendar_list[holiday_date] = holiday_title

        self.__calendar_list[year] = calendar_list
        return self.__calendar_list.get(year)

holiday_repo: HolidayCalendarRepository = HolidayCalendarRepository()