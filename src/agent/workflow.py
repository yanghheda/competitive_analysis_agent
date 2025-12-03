

import logging

from langgraph.graph import StateGraph

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from src.agent.states import AnalysisState
from src.agent.nodes import (
    get_planner_node,
    get_researcher_node,
    get_check_research_node,
    get_analyst_node,
    get_report_generator_node
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CompetitiveAnalysisWorkflow:
    """竞品分析工作流管理类"""
    
    def __init__(self):
        """初始化工作流"""
        self.workflow = self._build_workflow()
    
    @staticmethod
    def _build_workflow():
        """
        构建LangGraph工作流
        
        Returns:
            编译后的工作流对象
        """
        logger.info("开始构建工作流")
        
        # 创建状态图
        workflow = StateGraph[AnalysisState, None, AnalysisState, AnalysisState](AnalysisState)
        
        # 获取节点函数
        planner_node = get_planner_node()
        researcher_node = get_researcher_node()
        check_research_node = get_check_research_node()
        analyst_node = get_analyst_node()
        report_generator_node = get_report_generator_node()
        
        # 添加节点
        logger.info("添加工作流节点")
        workflow.add_node("planning", planner_node)
        workflow.add_node("research", researcher_node)
        workflow.add_node("check_research", check_research_node)
        workflow.add_node("analysis", analyst_node)
        workflow.add_node("generate_report", report_generator_node)
        
        # 设置开始节点
        workflow.set_entry_point("planning")
        
        # 定义条件边函数
        def should_research_again(state: AnalysisState) -> str:
            """判断是否需要重新研究"""
            if state.current_step == "research":
                logger.info(f"需要重新研究，当前重试次数: {state.retry_count}")
                return "research"
            return "analysis"
        
        # 添加边
        logger.info("定义工作流边和条件")
        workflow.add_edge("planning", "research")
        
        # 从研究节点到检查节点
        workflow.add_edge("research", "check_research")
        
        # 从检查节点到条件分支
        workflow.add_conditional_edges(
            "check_research",
            should_research_again,
            {
                "research": "research",
                "analysis": "analysis"
            }
        )
        
        # 从分析节点到报告生成节点
        workflow.add_edge("analysis", "generate_report")
        
        # 设置完成节点
        workflow.set_finish_point("generate_report")
        
        # 创建检查点存储器
        # memory = MemorySaver()
        
        # 编译工作流
        logger.info("编译工作流")
        compiled_workflow = workflow.compile()
        
        logger.info("工作流构建完成")
        return compiled_workflow
    
    def run(self, user_query: str, config: dict = None) -> AnalysisState:
        """
        运行工作流
        
        Args:
            user_query: 用户的分析需求
            config: 工作流配置参数
            
        Returns:
            最终的分析状态，包含完整报告
        """
        logger.info(f"开始运行工作流，用户需求: {user_query}")
        
        # 初始化状态
        initial_state = AnalysisState(
            user_query=user_query,
            current_step="start",
            retry_count=0,
            max_retries=3
        )
        
        # 设置配置
        if config is None:
            config = {"configurable": {"thread_id": "default_thread"}}
        
        # 运行工作流
        try:
            logger.info("执行工作流")
            result = self.workflow.invoke(initial_state, config=config)
            
            logger.info("工作流执行完成")
            logger.info(f"Token消耗统计: {result.token_stats}")
            
            return result
            
        except Exception as e:
            logger.error(f"工作流执行失败: {str(e)}")
            raise
    
    def stream(self, user_query: str, config: dict = None):
        """
        流式运行工作流
        
        Args:
            user_query: 用户的分析需求
            config: 工作流配置参数
            
        Yields:
            工作流的中间状态
        """
        logger.info(f"开始流式运行工作流，用户需求: {user_query}")
        
        # 初始化状态
        initial_state = AnalysisState(
            user_query=user_query,
            current_step="start",
            retry_count=0,
            max_retries=3
        )
        
        # 设置配置
        if config is None:
            config = {"configurable": {"thread_id": "default_thread"}}
        
        # 流式运行工作流
        try:
            logger.info("开始流式执行")
            for event in self.workflow.stream(initial_state, config=config):
                yield event
                
            logger.info("流式执行完成")
            
        except Exception as e:
            logger.error(f"流式执行失败: {str(e)}")
            raise


# 创建工作流实例
_workflow_instance = None

def get_workflow():
    """
    获取工作流单例
    
    Returns:
        工作流实例
    """
    global _workflow_instance
    if _workflow_instance is None:
        _workflow_instance = CompetitiveAnalysisWorkflow()
    return _workflow_instance

workflow_cli = CompetitiveAnalysisWorkflow().workflow

def run_analysis(user_query: str, config: dict = None) -> AnalysisState:
    """
    运行竞品分析
    
    Args:
        user_query: 用户的分析需求
        config: 配置参数
        
    Returns:
        分析结果
    """
    workflow = get_workflow()
    return workflow.run(user_query, config)


def stream_analysis(user_query: str, config: dict = None):
    """
    流式运行竞品分析
    
    Args:
        user_query: 用户的分析需求
        config: 配置参数
        
    Yields:
        分析的中间状态
    """
    workflow = get_workflow()
    return workflow.stream(user_query, config)


# 工作流版本信息
__version__ = "1.0.0"
__description__ = "基于LangGraph的自动化行业竞品分析智能体工作流"


if __name__ == "__main__":
    # 示例运行
    try:
        query = "分析AI绘画行业的主要竞品，包括Midjourney、DALL-E和Stable Diffusion"
        result = run_analysis(query)
        
        print("\n=== 竞品分析报告 ===\n")
        print(result.final_report)
        print("\n=== Token消耗 ===\n")
        print(result.token_stats)
        
    except Exception as e:
        print(f"运行失败: {e}")