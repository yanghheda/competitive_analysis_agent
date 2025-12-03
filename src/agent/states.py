from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class AnalysisState(BaseModel):
    """竞品分析智能体的状态管理"""
    # 用户输入
    user_query: str = Field(default="", description="用户的分析需求")
    
    # 规划师相关状态
    analysis_outline: Optional[List[Dict[str, Any]]] = Field(
        default=None, 
        description="分析大纲，包含需要分析的维度和要点"
    )
    
    # 研究员相关状态
    research_results: Optional[Dict[str, List[Dict[str, Any]]]] = Field(
        default_factory=dict, 
        description="研究员搜集的结果，按大纲维度组织"
    )
    missing_info: List[str] = Field(
        default_factory=list, 
        description="缺失的信息列表"
    )
    retry_count: int = Field(
        default=0, 
        description="重试次数"
    )
    max_retries: int = Field(
        default=3, 
        description="最大重试次数"
    )
    
    # 分析师相关状态
    analysis_data: Optional[Dict[str, Any]] = Field(
        default=None, 
        description="分析师生成的结构化分析数据"
    )
    
    # 最终报告状态
    final_report: Optional[str] = Field(
        default=None, 
        description="最终生成的分析报告"
    )
    
    # Token消耗统计
    token_stats: Dict[str, int] = Field(
        default_factory=dict, 
        description="各阶段的Token消耗统计"
    )
    
    # 工作流状态
    current_step: str = Field(
        default="start", 
        description="当前工作流步骤"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_query": "分析AI绘画行业的主要竞品",
                "analysis_outline": [
                    {"dimension": "市场概况", "points": ["市场规模", "增长率"]},
                    {"dimension": "主要竞品", "points": ["Midjourney", "DALL-E", "Stable Diffusion"]}
                ],
                "current_step": "planning"
            }
        }


class SearchResult(BaseModel):
    """搜索结果的模型"""
    query: str
    content: str
    source: str
    relevance: float = Field(default=0.0, ge=0.0, le=1.0)
    timestamp: str


class ToolResponse(BaseModel):
    """工具调用响应的模型"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    token_usage: Optional[Dict[str, int]] = None