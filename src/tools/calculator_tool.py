from langchain.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    计算数学表达式。
    Args:
        expression: 数学表达式，如 "2 + 3 * 4"
    Returns:
        计算结果
    """
    try:
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误: {str(e)}"