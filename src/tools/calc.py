from langchain_core.tools import tool

@tool
def add(a: int, b: int) -> int:
    """Складывает два целых числа и возвращает результат."""
    return a + b