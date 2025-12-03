#!/usr/bin/env python3
"""
竞品分析智能体运行脚本

这个脚本提供了一个简单的接口来运行竞品分析智能体。
用户可以直接通过命令行传入分析需求。
"""

import os
import sys
import logging
import argparse
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=getattr(logging, os.getenv('LOG_LEVEL', 'INFO')),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 确保可以导入agent包
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agent import run_analysis, stream_analysis


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='竞品分析智能体')
    parser.add_argument(
        '-q', '--query',
        type=str,
        required=True,
        help='要分析的竞品问题或需求'
    )
    parser.add_argument(
        '-s', '--stream',
        action='store_true',
        help='是否使用流式输出模式'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        help='输出报告的文件路径（.md格式）'
    )
    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()
    
    logger.info(f"开始竞品分析: {args.query}")
    
    try:
        if args.stream:
            # 流式运行模式
            print("\n=== 开始流式分析 ===\n")
            for event in stream_analysis(args.query):
                # 显示工作流的进度
                if 'planning' in event:
                    print("📝 正在制定分析大纲...")
                elif 'research' in event:
                    print("🔍 正在搜集研究信息...")
                elif 'check_research' in event:
                    print("✅ 正在检查研究质量...")
                elif 'analysis' in event:
                    print("📊 正在进行竞品分析...")
                elif 'generate_report' in event:
                    print("📄 正在生成最终报告...")
                    # 获取最终结果
                    result = event['generate_report']
                    print("\n=== 竞品分析报告 ===\n")
                    print(result.final_report)
                    print("\n=== 分析完成 ===\n")
                    print(f"Token消耗统计: {result.token_stats}")
                    
                    # 保存报告
                    if args.output:
                        save_report(result.final_report, args.output)
                    
        else:
            # 非流式运行模式
            print("\n=== 开始竞品分析 ===\n")
            print("正在分析，请稍候...")
            
            # 运行分析
            result = run_analysis(args.query)
            
            # 显示结果
            print("\n=== 竞品分析报告 ===\n")
            print(result.final_report)
            print("\n=== 分析完成 ===\n")
            print(f"Token消耗统计: {result.token_stats}")
            
            # 保存报告
            if args.output:
                save_report(result.final_report, args.output)
                
    except Exception as e:
        logger.error(f"分析失败: {str(e)}")
        print(f"错误: {str(e)}")
        sys.exit(1)


def save_report(report: str, output_path: str):
    """保存报告到文件"""
    try:
        # 确保文件扩展名为.md
        if not output_path.endswith('.md'):
            output_path += '.md'
        
        # 保存文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n报告已保存至: {os.path.abspath(output_path)}")
        
    except Exception as e:
        logger.error(f"保存报告失败: {str(e)}")
        print(f"警告: 无法保存报告 - {str(e)}")


def check_api_keys():
    """检查必要的API密钥"""
    required_keys = [
        ('OPENAI_API_KEY', 'OpenAI'),
        ('TAVILY_API_KEY', 'Tavily')
    ]
    
    missing_keys = []
    for key, name in required_keys:
        if not os.getenv(key) or os.getenv(key) == 'your_api_key_here':
            missing_keys.append((key, name))
    
    if missing_keys:
        print("\n⚠️  警告: 缺少必要的API密钥配置\n")
        for key, name in missing_keys:
            print(f"  - {name} API Key: 请在.env文件中设置 {key}")
        print("\n请先配置这些API密钥，然后再运行分析。")
        return False
    
    return True


if __name__ == "__main__":
    # 检查API密钥
    if check_api_keys():
        main()
    else:
        sys.exit(1)