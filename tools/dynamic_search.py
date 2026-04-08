#!/usr/bin/env python3
"""
动态联网搜索工具
Dynamic Web Search Tool

用法 / Usage:
    python dynamic_search.py "搜索内容"
    python dynamic_search.py "搜索内容" --output json
"""

import argparse
import json
import sys
import os
from datetime import datetime
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# Windows 下设置 UTF-8 输出，避免 UnicodeEncodeError
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        # Python 3.6 及以下版本
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 加载 .env 文件
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# API 配置 - 从环境变量读取
API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen-plus")

# 如果未设置环境变量，提示用户
if not API_KEY:
    print("警告: 未设置 DASHSCOPE_API_KEY 环境变量", file=sys.stderr)
    print(f"请在项目根目录创建 .env 文件并设置 API Key", file=sys.stderr)


class WebSearcher:
    """联网搜索器"""

    def __init__(self, api_key=None, base_url=None):
        """初始化搜索器"""
        self.api_key = api_key or API_KEY
        self.base_url = base_url or BASE_URL
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def search(self, query_content, output_format="text"):
        """
        执行联网搜索

        Args:
            query_content: 查询内容
            output_format: 输出格式 (text/json)

        Returns:
            搜索结果
        """
        try:
            completion = self.client.chat.completions.create(
                model=MODEL,
                messages=[{"role": "user", "content": query_content}],
                extra_body={
                    "enable_search": True,
                    "search_options": {
                        "forced_search": True,
                    }
                }
            )

            result = completion.choices[0].message.content

            if output_format == "json":
                return {
                    "query": query_content,
                    "result": result,
                    "timestamp": datetime.now().isoformat(),
                    "model": MODEL
                }
            return result

        except Exception as e:
            error_msg = f"搜索失败: {str(e)}"
            if output_format == "json":
                return {
                    "query": query_content,
                    "error": error_msg,
                    "timestamp": datetime.now().isoformat()
                }
            return error_msg


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='联网搜索工具',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        'query',
        nargs='?',
        help='搜索内容'
    )
    parser.add_argument(
        '--file',
        help='从文件读取搜索内容'
    )
    parser.add_argument(
        '--output',
        choices=['text', 'json'],
        default='text',
        help='输出格式（默认: text）'
    )
    parser.add_argument(
        '--api-key',
        help='API密钥（可选）'
    )

    args = parser.parse_args()

    # 初始化搜索器
    searcher = WebSearcher(api_key=args.api_key)

    # 获取搜索内容
    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            query_content = f.read().strip()
    elif args.query:
        query_content = args.query
    else:
        # 从标准输入读取
        query_content = sys.stdin.read().strip()

    if not query_content:
        parser.print_help()
        sys.exit(1)

    # 执行搜索
    result = searcher.search(query_content, output_format=args.output)

    # 输出结果
    if args.output == 'json':
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result)


if __name__ == "__main__":
    main()
