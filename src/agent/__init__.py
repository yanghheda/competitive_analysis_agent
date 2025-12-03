"""
基于LangGraph的自动化行业竞品分析智能体

提供规划师、研究员、分析师三个角色化智能体，实现端到端的竞品分析流程。
"""

from src.agent.states import AnalysisState, SearchResult, ToolResponse
from src.agent.tools import (
    search_internet,
    scrape_webpage,
    analyze_competitors,
    summarize_research,
    get_tools
)
from src.agent.nodes import (
    get_planner_node,
    get_researcher_node,
    get_check_research_node,
    get_analyst_node,
    get_report_generator_node
)
from src.agent.workflow import (
    CompetitiveAnalysisWorkflow,
    get_workflow,
    run_analysis,
    stream_analysis,
    __version__,
    __description__,
    workflow_cli
)

__all__ = [
    # 状态类
    "AnalysisState",
    "SearchResult",
    "ToolResponse",
    
    # 工具函数
    "search_internet",
    "scrape_webpage",
    "analyze_competitors",
    "summarize_research",
    "get_tools",
    
    # 节点函数
    "get_planner_node",
    "get_researcher_node",
    "get_check_research_node",
    "get_analyst_node",
    "get_report_generator_node",
    
    # 工作流相关
    "CompetitiveAnalysisWorkflow",
    "get_workflow",
    "run_analysis",
    "stream_analysis",
    
    # 版本信息
    "__version__",
    "__description__",

    # cli
    "workflow_cli"
]

# 版本信息
__version__ = "1.0.0"
__author__ = "Competitive Analysis Team"
__email__ = "team@competitive-analysis.com"
__license__ = "MIT"