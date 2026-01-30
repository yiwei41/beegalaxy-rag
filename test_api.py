"""
测试 API 服务器的 Python 脚本
Usage: python test_api.py
"""

import requests
import json

# API 配置
API_URL = "http://localhost:5000/api/ask"

def test_ask(question: str) -> dict:
    """
    向 API 发送问题并获取回答
    
    Args:
        question: 用户问题
    
    Returns:
        API 响应的 JSON 数据
    """
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "question": question
    }
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "无法连接到 API 服务器，请确保已启动 python api.py", "success": False}
    except requests.exceptions.RequestException as e:
        return {"error": str(e), "success": False}


def main():
    # 测试问题
    question = "介绍一些Quant interview的要求"
    
    print("=" * 60)
    print("测试 API 服务器")
    print("=" * 60)
    print(f"\n问题: {question}\n")
    print("正在请求 API...")
    
    result = test_ask(question)
    
    print("\n" + "-" * 60)
    print("API 响应:")
    print("-" * 60)
    
    if result.get("success"):
        print(f"\n✅ 成功!")
        print(f"\n回答:\n{result.get('answer', 'N/A')}")
        print(f"\n检索片段数: {result.get('sources_count', 'N/A')}")
    else:
        print(f"\n❌ 失败!")
        print(f"错误: {result.get('error', '未知错误')}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
