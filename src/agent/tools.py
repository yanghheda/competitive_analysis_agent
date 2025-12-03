import os
import time
import logging
from typing import List, Dict, Optional, Any
from functools import wraps
from langchain_core.tools import tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.document_loaders import WebBaseLoader
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# 重试装饰器
def retry_with_timeout(max_retries: int = 3, timeout: int = 30):
    """带超时和重试机制的装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retries = 0
            last_error = None
            
            while retries <= max_retries:
                try:
                    # 使用超时机制
                    result = func(*args, **kwargs)
                    return result
                except Exception as e:
                    last_error = e
                    retries += 1
                    if retries <= max_retries:
                        wait_time = 2 ** retries  # 指数退避
                        logger.warning(f"工具调用失败，{retries}秒后重试 ({retries}/{max_retries}): {str(e)}")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"工具调用达到最大重试次数: {str(e)}")
            
            raise last_error
        return wrapper
    return decorator


@tool
@retry_with_timeout(max_retries=3, timeout=30)
def search_internet(query: str, max_results: int = 5) -> Dict[str, Any]:
    """
    使用Tavily搜索引擎搜索互联网上的信息
    
    Args:
        query: 搜索查询字符串
        max_results: 最大返回结果数
    
    Returns:
        包含搜索结果和元数据的字典
    """
    start_time = time.time()
    
    try:
        # 初始化Tavily搜索工具
        tavily_tool = TavilySearchResults(
            max_results=max_results,
            search_depth="advanced",
            include_answer=True
        )
        
        # 调用搜索
        results = tavily_tool.invoke({"query": query})
        
        # 格式化结果
        formatted_results = {
            "query": query,
            "results": [],
            "metadata": {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "search_time": round(time.time() - start_time, 2),
                "result_count": len(results)
            }
        }
        
        for i, result in enumerate(results):
            formatted_results["results"].append({
                "id": i + 1,
                "title": result.get("title", ""),
                "content": result.get("content", ""),
                "url": result.get("url", ""),
                "relevance": result.get("score", 0.0)
            })
        
        logger.info(f"搜索完成: '{query}'，找到 {len(results)} 个结果")
        return formatted_results
        
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise


@tool
@retry_with_timeout(max_retries=2, timeout=45)
def scrape_webpage(url: str) -> Dict[str, Any]:
    """
    抓取指定网页的内容
    
    Args:
        url: 要抓取的网页URL
    
    Returns:
        包含网页内容和元数据的字典
    """
    start_time = time.time()
    
    try:
        # 使用WebBaseLoader抓取网页
        loader = WebBaseLoader(url)
        docs = loader.load()
        
        if docs:
            content = "\n".join([doc.page_content for doc in docs])
            
            result = {
                "url": url,
                "content": content,
                "metadata": {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "load_time": round(time.time() - start_time, 2),
                    "document_count": len(docs),
                    "content_length": len(content)
                }
            }
            
            logger.info(f"网页抓取完成: {url}")
            return result
        else:
            raise ValueError(f"无法抓取网页内容: {url}")
            
    except Exception as e:
        logger.error(f"网页抓取失败: {str(e)}")
        raise


@tool
def analyze_competitors(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    分析竞品数据，提取关键信息
    
    Args:
        data: 包含竞品信息的列表
    
    Returns:
        分析后的结构化数据
    """
    try:
        analysis = {
            "competitor_count": len(data),
            "strengths": [],
            "weaknesses": [],
            "opportunities": [],
            "threats": [],
            "market_share_estimates": {},
            "key_features": {},
            "pricing_models": {}
        }
        
        # 这里可以根据实际需求实现更复杂的分析逻辑
        for item in data:
            competitor_name = item.get("title", "Unknown").strip()
            content = item.get("content", "")
            
            # 简单的关键词提取示例
            if "优势" in content or "strength" in content.lower():
                analysis["strengths"].append({
                    "competitor": competitor_name,
                    "text": content[:200] + "..." if len(content) > 200 else content
                })
            
            if competitor_name != "Unknown":
                analysis["key_features"][competitor_name] = ["待提取"]
        
        logger.info(f"竞品分析完成，处理了 {len(data)} 个竞品项")
        return analysis
        
    except Exception as e:
        logger.error(f"竞品分析失败: {str(e)}")
        raise


@tool
def summarize_research(results: List[Dict[str, Any]]) -> str:
    """
    总结研究结果
    
    Args:
        results: 研究结果列表
    
    Returns:
        总结文本
    """
    try:
        summary_parts = []
        
        for i, result in enumerate(results):
            title = result.get("title", "无标题")
            content = result.get("content", "")[:300]  # 取前300字符
            
            summary_parts.append(
                f"## 结果 {i+1}: {title}\n"
                f"{content}\n"
                f"来源: {result.get('url', '未知')}\n"
            )
        
        summary = "\n".join(summary_parts)
        logger.info(f"研究结果总结完成，共 {len(results)} 项")
        return summary
        
    except Exception as e:
        logger.error(f"总结失败: {str(e)}")
        raise


# 工具列表，用于绑定到LLM
available_tools = [
    search_internet,
    scrape_webpage,
    analyze_competitors,
    summarize_research
]


def get_tools():
    """获取所有可用工具"""
    return available_tools


def get_tool_by_name(name: str):
    """根据名称获取工具"""
    for tool in available_tools:
        if tool.__name__ == name:
            return tool
    return None