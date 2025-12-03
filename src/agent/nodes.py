import logging
import os
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from src.agent.states import AnalysisState
from src.agent.tools import get_tools

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentNodes:
    def __init__(self):
        """初始化节点处理器"""
        # 使用qwen-plus模型
        self.llm = ChatOpenAI(
            model="qwen-plus",
            api_key=os.getenv("DASHSCOPE_API_KEY"),
            base_url=os.getenv("DASHSCOPE_BASE_URL"),
            temperature=0.3
        )
        self.tools = get_tools()
        self.llm_with_tools = self.llm.bind_tools(self.tools)
    
    def planner_node(self, state: AnalysisState) -> Dict[str, Any]:
        """
        规划师节点：根据用户需求制定分析大纲
        """
        logger.info("进入规划师节点")
        
        # 创建规划提示模板
        planning_prompt = ChatPromptTemplate.from_template(
            """
            你是一位专业的竞品分析规划师。请根据用户的需求，制定一份详细的竞品分析大纲。
            
            用户需求: {user_query}
            
            请为这个分析任务制定一个结构化的大纲，包括以下方面：
            1. 市场概况分析
            2. 主要竞品识别
            3. 竞品功能对比
            4. 技术优势分析
            5. 商业模式对比
            6. 市场策略评估
            7. 发展趋势预测
            
            对于每个方面，请列出3-5个具体的分析要点。
            
            请以JSON格式输出，格式如下：
            {{
              "analysis_outline": [
                {{
                  "dimension": "市场概况分析",
                  "points": ["要点1", "要点2", "要点3"]
                }},
                ...
              ]
            }}
            """
        )
        
        # 创建规划链
        planning_chain = planning_prompt | self.llm | JsonOutputParser()
        
        try:
            # 执行规划
            result = planning_chain.invoke({"user_query": state.user_query})
            
            # 记录Token消耗
            token_usage = {"planning": result.get("token_usage", {}).get("total_tokens", 0)}
            
            logger.info(f"规划师完成，生成了 {len(result['analysis_outline'])} 个分析维度")
            
            return {
                "analysis_outline": result["analysis_outline"],
                "current_step": "research",
                "token_stats": {**state.token_stats, **token_usage}
            }
            
        except Exception as e:
            logger.error(f"规划师节点执行失败: {str(e)}")
            raise
    
    def researcher_node(self, state: AnalysisState) -> Dict[str, Any]:
        """
        研究员节点：根据大纲执行搜索和信息搜集
        """
        logger.info("进入研究员节点")
        
        if not state.analysis_outline:
            raise ValueError("分析大纲未定义")
        
        # 初始化研究结果字典
        research_results = state.research_results or {}
        missing_info = []
        total_token_usage = 0
        
        try:
            # 为每个分析维度执行搜索
            for dimension in state.analysis_outline:
                dimension_name = dimension["dimension"]
                dimension_results = []
                
                # 为每个要点执行搜索
                for point in dimension["points"]:
                    search_query = f"{state.user_query} {dimension_name} {point}"
                    
                    # 创建搜索提示
                    search_prompt = ChatPromptTemplate.from_template(
                        """
                        请为以下分析要点生成一个精确的搜索查询：
                        主题: {user_query}
                        维度: {dimension}
                        要点: {point}
                        
                        返回一个最能获取相关信息的搜索查询字符串。
                        """
                    )
                    
                    # 生成优化的搜索查询
                    search_chain = search_prompt | self.llm
                    optimized_query = search_chain.invoke({
                        "user_query": state.user_query,
                        "dimension": dimension_name,
                        "point": point
                    }).content.strip()
                    
                    logger.info(f"执行搜索: {optimized_query}")
                    
                    # 调用搜索工具
                    from src.agent.tools import search_internet
                    search_result = search_internet.invoke({
                        "query": optimized_query,
                        "max_results": 3
                    })
                    
                    # 收集结果
                    dimension_results.extend(search_result["results"])
                    
                    # 检查结果相关性
                    if not any(r["relevance"] > 0.5 for r in search_result["results"]):
                        missing_info.append(f"{dimension_name}: {point}")
                
                # 保存该维度的结果
                research_results[dimension_name] = dimension_results
            
            # 更新状态
            return {
                "research_results": research_results,
                "missing_info": missing_info,
                "retry_count": state.retry_count + 1,
                "current_step": "check_research",
                "token_stats": state.token_stats  # 这里需要合并实际的token使用
            }
            
        except Exception as e:
            logger.error(f"研究员节点执行失败: {str(e)}")
            raise
    
    def check_research_node(self, state: AnalysisState) -> Dict[str, Any]:
        """
        检查节点：验证研究结果的质量
        """
        logger.info("进入检查节点")
        
        # 创建检查提示
        check_prompt = ChatPromptTemplate.from_template(
            """
            你是一位严格的信息质量检查专家。请评估以下研究结果是否满足分析大纲的要求。
            
            分析大纲: {outline}
            研究结果: {research_results}
            潜在缺失信息: {missing_info}
            
            请评估：
            1. 研究结果是否覆盖了大纲中的所有关键维度
            2. 每个维度的信息是否足够详细和相关
            3. 是否需要进一步搜索补充信息
            
            输出格式：
            {{
              "quality_score": 0-10分,
              "satisfactory": true/false,
              "reasons": ["原因1", "原因2"],
              "additional_searches": ["需要补充搜索的内容1", "需要补充搜索的内容2"]
            }}
            """
        )
        
        # 创建检查链
        check_chain = check_prompt | self.llm | JsonOutputParser()
        
        try:
            # 执行检查
            check_result = check_chain.invoke({
                "outline": state.analysis_outline,
                "research_results": state.research_results,
                "missing_info": state.missing_info
            })
            
            logger.info(f"研究质量评分: {check_result['quality_score']}, 是否满意: {check_result['satisfactory']}")
            
            # 判断下一步
            if check_result["satisfactory"] or state.retry_count >= state.max_retries:
                return {
                    "missing_info": check_result.get("additional_searches", []),
                    "current_step": "analysis",
                    "token_stats": state.token_stats
                }
            else:
                # 需要重新搜索
                return {
                    "missing_info": check_result.get("additional_searches", []),
                    "current_step": "research",
                    "token_stats": state.token_stats
                }
                
        except Exception as e:
            logger.error(f"检查节点执行失败: {str(e)}")
            raise
    
    def analyst_node(self, state: AnalysisState) -> Dict[str, Any]:
        """
        分析师节点：分析研究结果，生成结构化分析数据
        """
        logger.info("进入分析师节点")
        
        # 创建分析提示
        analysis_prompt = ChatPromptTemplate.from_template(
            """
            你是一位专业的竞品分析师。请根据收集到的研究结果，进行深入分析。
            
            用户需求: {user_query}
            分析大纲: {outline}
            研究结果: {research_results}
            
            请生成一份结构化的分析报告，包括：
            1. 市场概况分析
            2. 主要竞品对比
            3. 竞争优势分析
            4. 劣势与挑战
            5. 市场机会
            6. 战略建议
            
            请以JSON格式输出，确保数据结构清晰，分析深入。
            """
        )
        
        # 创建分析链
        analysis_chain = analysis_prompt | self.llm | JsonOutputParser()
        
        try:
            # 执行分析
            analysis_data = analysis_chain.invoke({
                "user_query": state.user_query,
                "outline": state.analysis_outline,
                "research_results": state.research_results
            })
            
            logger.info("分析师完成结构化分析")
            
            return {
                "analysis_data": analysis_data,
                "current_step": "generate_report",
                "token_stats": state.token_stats
            }
            
        except Exception as e:
            logger.error(f"分析师节点执行失败: {str(e)}")
            raise
    
    def report_generator_node(self, state: AnalysisState) -> Dict[str, Any]:
        """
        报告生成节点：生成最终的Markdown格式报告
        """
        logger.info("进入报告生成节点")
        
        # 创建报告生成提示
        report_prompt = ChatPromptTemplate.from_template(
            """
            你是一位专业的报告撰写专家。请根据分析数据，生成一份格式良好的Markdown分析报告。
            
            用户需求: {user_query}
            分析数据: {analysis_data}
            
            报告要求：
            1. 使用Markdown格式，包括标题、小标题、列表等
            2. 内容要结构清晰，重点突出
            3. 语言要专业、客观
            4. 包含图表建议（用文字描述）
            5. 最后要有总结和建议部分
            
            请直接输出Markdown格式的报告内容。
            """
        )
        
        # 创建报告生成链
        report_chain = report_prompt | self.llm
        
        try:
            # 生成报告
            report = report_chain.invoke({
                "user_query": state.user_query,
                "analysis_data": state.analysis_data
            }).content
            
            logger.info("最终报告生成完成")
            
            return {
                "final_report": report,
                "current_step": "complete",
                "token_stats": state.token_stats
            }
            
        except Exception as e:
            logger.error(f"报告生成节点执行失败: {str(e)}")
            raise


# 创建全局节点实例
_agent_nodes_instance = None

def get_agent_nodes():
    """获取节点实例"""
    global _agent_nodes_instance
    if _agent_nodes_instance is None:
        _agent_nodes_instance = AgentNodes()
    return _agent_nodes_instance


# 定义节点函数，供workflow使用
def get_planner_node():
    nodes = get_agent_nodes()
    return nodes.planner_node

def get_researcher_node():
    nodes = get_agent_nodes()
    return nodes.researcher_node

def get_check_research_node():
    nodes = get_agent_nodes()
    return nodes.check_research_node

def get_analyst_node():
    nodes = get_agent_nodes()
    return nodes.analyst_node

def get_report_generator_node():
    nodes = get_agent_nodes()
    return nodes.report_generator_node