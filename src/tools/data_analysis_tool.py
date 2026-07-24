import pandas as pd
from langchain.tools import tool


@tool
def analyze_csv(file_path: str, query: str) -> str:
    """
    使用Pandas分析CSV文件数据。
    Args:
        file_path: CSV文件路径
        query: 分析需求，如 "计算平均销售额"
    Returns:
        分析结果
    """
    try:
        df = pd.read_csv(file_path)

        analysis_map = {
            "describe": df.describe().to_string(),
            "head": df.head().to_string(),
            "info": df.info().to_string() if hasattr(df.info(), "to_string") else str(df.info()),
            "shape": str(df.shape),
            "columns": str(df.columns.tolist()),
        }

        for key in analysis_map:
            if key in query.lower():
                return analysis_map[key]

        return f"数据预览:\n{df.head().to_string()}\n\n列名: {df.columns.tolist()}\n\n数据形状: {df.shape}"
    except Exception as e:
        return f"数据分析失败: {str(e)}"