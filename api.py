"""
Flask API 服务器：提供问答接口给前端调用
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import faiss

from faiss_demo import load_meta, search, INDEX_FILE_PATH, META_FILE_PATH, DEFAULT_TOP_K
from generation import generate_answer

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 全局变量：加载 FAISS index 和 meta（启动时加载一次）
index = None
meta = None


def init_faiss():
    """初始化 FAISS index 和 meta"""
    global index, meta
    if os.path.exists(INDEX_FILE_PATH) and os.path.exists(META_FILE_PATH):
        print("加载 FAISS index...")
        index = faiss.read_index(INDEX_FILE_PATH)
        meta = load_meta(META_FILE_PATH)
        print("FAISS index 加载完成")
    else:
        print(f"警告：找不到 index 文件")
        print(f"Index 路径: {INDEX_FILE_PATH}")
        print(f"Meta 路径: {META_FILE_PATH}")


@app.route('/api/ask', methods=['POST'])
def ask():
    """
    问答接口
    
    Request JSON:
        { "question": "用户的问题" }
    
    Response JSON:
        { "answer": "AI 生成的回答", "success": true }
        或
        { "error": "错误信息", "success": false }
    """
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({'error': '问题不能为空', 'success': False}), 400
        
        if index is None or meta is None:
            return jsonify({'error': 'FAISS index 未加载，请先创建索引', 'success': False}), 500
        
        # 从 FAISS 检索相关内容
        print(f"检索问题: {question}")
        search_results = search(index=index, meta=meta, query=question, top_k=DEFAULT_TOP_K)
        
        # 将检索结果合并成 context
        context_parts = []
        for i, r in enumerate(search_results, 1):
            context_parts.append(f"[片段 {i}] {r['text']}")
        context = "\n\n".join(context_parts)
        
        print(f"检索到 {len(search_results)} 个相关片段")
        
        # 生成答案
        answer = generate_answer(context_text=context, user_question=question)
        
        return jsonify({
            'answer': answer,
            'success': True,
            'sources_count': len(search_results)
        })
        
    except Exception as e:
        print(f"错误: {str(e)}")
        return jsonify({'error': str(e), 'success': False}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """健康检查接口"""
    return jsonify({
        'status': 'ok',
        'index_loaded': index is not None,
        'meta_loaded': meta is not None
    })


if __name__ == '__main__':
    init_faiss()
    print("启动 Flask API 服务器...")
    print("API 地址: http://localhost:5000")
    print("问答接口: POST http://localhost:5000/api/ask")
    app.run(host='0.0.0.0', port=5000, debug=True)
