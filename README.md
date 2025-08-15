## Приложение к докладу "Инструменты для AI-агентов на базе LangChain"

### Подготовка окружения

Установка Ollama:

```sh
# для Linux/macOS
curl -fsSL https://ollama.com/install.sh | sh
# для Windows (G5D57 Winget)
winget install Ollama.Ollama
```

Загрузка модели:

```sh
ollama pull qwen3:1.7b
```

Запуск Ollama (в отдельном терминале):

```sh
ollama serve
```

Далее создаем виртуальное окружение:

```sh
python -m venv src/venv
```

Заходим в виртуальное окружение:

```sh
source src/venv/bin/activate
```

Устанавливаем зависимости:

```sh
pip install -r src/requirements.txt
```

### Базовые примеры:

* src/example/curent_date.py - запрос текущей даты без инструментов
* src/example/current_date_tool.py - запрос текущей даты с инструментом get_current_date
* src/example/current_weekday.py - запрос текущего дня недели без инструментов
* src/example/current_weekday_tool.py - запрос текущего дня недели с инструментом get_day_of_week

Запуск кода осуществлояется выполнением команды:

```sh
python [путь к файлу с примером]
```

Например:

```sh
python src/example/curent_date.py
```

### Интерактивные cli агенты:

#### Базовый агент с демонстрацией вызовов инструментов через invoke - src/base_agent.py

Запуск:

```sh
python src/base_agent.py
```

Подключенные исрументы:

* get_current_date - запрос текущей даты
* get_day_of_week - запрос текущего дня недели
* currency_rate - запрос курса валют
* HolidayCalendar - запрос ближайшего гос. праздника
* get_holiday_list - запрос списка гос. праздников

#### Реактивный агент созданный через функцию create_react_agent - src/react_agent.py

Запуск:

```sh
python src/react_agent.py
```

Подключенные исрументы:

* get_current_date - запрос текущей даты
* get_day_of_week - запрос текущего дня недели
* currency_rate - запрос курса валют
* HolidayCalendar - запрос ближайшего гос. праздника
* get_holiday_list - запрос списка гос. праздников

#### Агент для работы с внешним сервисом через openapi спецификацию - src/openapi_agent_new.py

Сначала надо завести переменные окружения из файла .env, для этого переименовываем файл src/.env_example в src/.env и заполняем значения переменных, где:

* AUTH - значение заголовка Authorization
* SPEC_PATH - путь к спецификации openapi
* BASE_URL - базовый URL REST API сервиса куда будут отправляться запросы

Запуск:

```sh
python src/openapi_agent_new.py
```

Подключенные инструменты:

* OpenAPIClientGenerator - генератор инструментов на основе спецификации openapi

#### Список инструментов:

* src/tools/currency.py - инструменты для работы с курсом валют
* src/tools/date.py - инструменты для работы с текущей датой
* src/tools/holiday_calendar.py - инструменты запроса гос. правздников
* src/openapi_client_gen.py - генератор инструметов для работы с REST API