import requests
import yaml
from typing import Dict, Any, Optional, Callable
from functools import wraps
import inspect
from pydantic import BaseModel, Field, create_model
from langchain.tools import BaseTool, StructuredTool
from typing import Type, List

class OpenAPIClientGenerator:
    spec: dict
    base_url: str
    session: requests.Session
    functions: dict[str, callable]
    headers: dict[str, str]

    def __init__(self, openapi_spec: Dict[str, Any], base_url: Optional[str] = None, headers: dict[str, str] = {}):
        """
        Генератор клиента API на основе OpenAPI спецификации
        
        :param openapi_spec: Словарь с OpenAPI спецификацией
        :param base_url: Базовый URL API (если не указан в спецификации)
        """
        self.spec = openapi_spec
        self.base_url = base_url or self.spec.get('servers', [{}])[0].get('url', '')
        self.session = requests.Session()
        self.functions = {}
        self.headers = headers
        
        # Генерируем функции при инициализации
        #self._generate_functions()

    def _generate_functions(self):
        """Генерирует функции для всех endpoints из спецификации"""
        for path, path_item in self.spec['paths'].items():
            for method, operation in path_item.items():
                if method.lower() in ['get']: #, 'post', 'put', 'delete', 'patch']:
                    self._create_api_function(path, method, operation)

    def _create_api_function(self, path: str, method: str, operation: Dict[str, Any]):
        """Создает функцию для конкретного endpoint"""
        operation_id = operation.get('operationId', f"{method}_{path[1:].replace('/', '_')}")
        
        @wraps(lambda: None)  # Декоратор для сохранения метаданных
        def api_function(**kwargs):
            return self._make_request(path, method, operation, kwargs)
        
        # Настраиваем метаданные функции
        api_function.__name__ = operation_id
        api_function.__doc__ = self._generate_docstring(operation)
        
        # Добавляем параметры в сигнатуру функции
        api_function.__signature__ = self._generate_signature(operation)
        
        self.functions[operation_id] = api_function
        setattr(self, operation_id, api_function)

    def _make_request(self, path: str, method: str, operation: Dict[str, Any], params: Dict[str, Any]):
        """Выполняет HTTP-запрос"""
        url = self._build_url(path, params)
        headers = self._prepare_headers(operation, params)
        body = self._prepare_body(operation, params)
        query_params = self._prepare_query_params(operation, params)
        
        response = self.session.request(
            method=method,
            url=url,
            headers=headers,
            params=query_params,
            json=body
        )
        
        response.raise_for_status()
        return response.json()

    def _build_url(self, path: str, params: Dict[str, Any]) -> str:
        """Заменяет параметры пути в URL"""
        url = f"{self.base_url}{path}"
        for param, value in params.items():
            if f'{{{param}}}' in url:
                url = url.replace(f'{{{param}}}', str(value))
        return url

    def _prepare_headers(self, operation: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, str]:
        """Подготавливает заголовки запроса"""
        headers = self.headers
        headers['Content-Type'] = 'application/json'
        
        if 'security' in self.spec:
            # Здесь можно добавить логику для аутентификации
            pass
            
        return headers

    def _prepare_body(self, operation: Dict[str, Any], params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Подготавливает тело запроса"""
        if 'requestBody' not in operation:
            return None
            
        content = operation['requestBody'].get('content', {})
        if 'application/json' in content:
            schema = content['application/json']['schema']
            return self._filter_params_by_schema(params, schema)
            
        return None

    def _prepare_query_params(self, operation: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, str]:
        """Подготавливает параметры запроса"""
        query_params = {}
        
        for param in operation.get('parameters', []):
            if param['in'] == 'query' and param['name'] in params:
                query_params[param['name']] = params[param['name']]
                
        return query_params

    def _filter_params_by_schema(self, params: Dict[str, Any], schema: Dict[str, Any]) -> Dict[str, Any]:
        """Фильтрует параметры по схеме"""
        if 'properties' not in schema:
            return params
            
        return {k: v for k, v in params.items() if k in schema['properties']}

    def _generate_docstring(self, operation: Dict[str, Any]) -> str:
        """Генерирует docstring для функции"""
        summary = operation.get('summary', '')
        description = operation.get('description', '')
        params = "\n".join(
            f":param {param['name']}: {param.get('description', '')}"
            for param in operation.get('parameters', [])
        )
        
        return f"""{summary}\n\n{description}\n\n{params}"""
 
    def _generate_signature(self, operation: Dict[str, Any]) -> inspect.Signature:
        """Генерирует сигнатуру функции с параметрами"""
        parameters:  list[inspect.Parameter] = self._generate_parameters(operation)
        return self._generate_signature_by_parameters(parameters)
    
    def _generate_signature_by_parameters(self, parameters:  list[inspect.Parameter]) -> inspect.Signature:
        """Генерирует сигнатуру функции по переданным параметрам"""
        return inspect.Signature(parameters)
    

    def _generate_parameters(self, operation: Dict[str, Any]) -> list[inspect.Parameter]:
        parameters = []
        
        # Параметры пути
        for param in operation.get('parameters', []):
            if param['in'] == 'path':
                param_type = self._map_openapi_type_to_python(param.get('schema', {}))
                parameters.append(
                    inspect.Parameter(
                        param['name'],
                        inspect.Parameter.POSITIONAL_OR_KEYWORD,
                        annotation=param_type
                    )
                )
        
        # Параметры запроса
        for param in operation.get('parameters', []):
            if param['in'] == 'query':
                param_type = self._map_openapi_type_to_python(param.get('schema', {}))
                is_required: bool = param.get('required', False)
                parameters.append(
                    inspect.Parameter(
                        param['name'],
                        inspect.Parameter.KEYWORD_ONLY,
                        annotation=param_type if is_required else Optional[param_type],
                        default=None if param.get('required', False) else ...
                    )
                )
        
        # Тело запроса
        if 'requestBody' in operation:
            parameters.append(
                inspect.Parameter(
                    'body',
                    inspect.Parameter.KEYWORD_ONLY,
                    annotation=Dict[str, Any]
                )
            )

        return parameters

    @classmethod
    def from_url(cls, url: str, base_url: Optional[str] = None, headers: dict[str, str] = {}) -> 'OpenAPIClientGenerator':
        """Создает генератор из URL OpenAPI спецификации"""
        response = requests.get(url)
        response.raise_for_status()
        spec = yaml.safe_load(response.text)
        return cls(spec, base_url, headers=headers)

    @classmethod
    def from_file(cls, file_path: str, base_url: Optional[str] = None, headers: dict[str, str] = {}) -> 'OpenAPIClientGenerator':
        """Создает генератор из файла OpenAPI спецификации"""
        with open(file_path, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        return cls(spec, base_url, headers=headers)

    def get_all_functions(self) -> Dict[str, Callable]:
        """Возвращает все сгенерированные функции"""
        if not self.functions:
            self._generate_functions()
        return self.functions
    
    def get_all_tools(self) -> list[BaseTool]:
        """Создает типизированные инструменты LangChain"""
        tools = []
        
        for func_name, func in self.functions.items():
            # Создаем динамическую модель для аргументов
            fields = {}
            sig = inspect.signature(func)
            return_type = func.__annotations__.get('return', Any)
            
            for name, param in sig.parameters.items():
                param_type = param.annotation
                field_info = Field(
                    None,
                    description=f"Параметр {name} для {func_name}",
                    validate_default=False
                )
                
                fields[name] = (param_type, field_info)
            
            # Создаем модель аргументов с create_model
            ArgsModel = type(
                f"{func_name}Args",
                (BaseModel,),
                {
                    "__annotations__": {n: t for n, (t, _) in fields.items()},
                    **{n: f for n, (_, f) in fields.items()}
                }
            )

            # Создаем кастомный инструмент
            tool = StructuredTool.from_function(
                name=func_name,
                func=func,
                description = func.__doc__ or f"Инструмент для вызова {func_name} API",
                args_schema = ArgsModel
            )

            
            tools.append(tool)
        
        return tools
    
    def _map_openapi_type_to_python(self, param_schema: Dict[str, Any]) -> Type:
        """Преобразует типы из OpenAPI в Python-типы"""
        type_map = {
            'string': str,
            'integer': int,
            'number': float,
            'boolean': bool,
            'array':  list,
            'object': Dict[str, Any]
        }
        
        if '$ref' in param_schema:
            # Для ссылок на схемы используем Dict (можно улучшить)
            return Dict[str, Any]
        
        param_type = param_schema.get('type', 'string')
        if param_type == 'array':
            items_type = self._map_openapi_type_to_python(param_schema.get('items', {}))
            return List[items_type]
        
        return type_map.get(param_type, str)