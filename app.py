"""
Flask веб-приложение для RAG системы на основе PubMed статей
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sys
import os

# Добавляем пути
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'src'))

# Импорты
try:
    import config
    from rag_chain import RAGChain
    
    app = Flask(__name__)
    CORS(app)
    
    # Инициализация RAG
    print("🚀 Инициализация RAG системы...")
    rag = RAGChain(collection_name="pubmed_articles")
    print("✅ RAG система готова!")
    
except Exception as e:
    print(f"❌ Ошибка инициализации: {e}")
    import traceback
    traceback.print_exc()
    
    app = Flask(__name__)
    CORS(app)
    rag = None


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/ask', methods=['POST'])
def ask_question():
    if rag is None:
        return jsonify({
            'error': 'RAG system not initialized. Check logs.',
            'answer': None,
            'sources': []
        }), 500
    
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        n_results = data.get('n_results', 10)
        
        if not question:
            return jsonify({'error': 'Question cannot be empty'}), 400
        
        print(f"\n📝 Question: {question}")
        
        result = rag.ask(question, n_results=n_results)
        
        formatted_sources = []
        for source in result['sources']:
            formatted_sources.append({
                'pmid': source['metadata'].get('pmid', 'N/A'),
                'title': source['metadata'].get('title', 'N/A'),
                'category': source['metadata'].get('category', 'N/A'),
                'similarity': round(source['similarity'], 3),
                'text_preview': source['text'][:200] + '...' if len(source['text']) > 200 else source['text']
            })
        
        return jsonify({
            'answer': result['answer'],
            'sources': formatted_sources,
            'query': question,
            'model': result['model'],
            'error': None
        })
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    if rag is None:
        return jsonify({'total_chunks': 0, 'error': 'System not ready'})
    try:
        stats = rag.embedding_manager.get_stats()
        return jsonify(stats)
    except Exception as e:
        print(f"Stats error: {e}")
        return jsonify({'total_chunks': 0, 'error': str(e)})


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 7860))
    print(f"\n🌐 Server running on port: {port}")
    app.run(debug=False, host='0.0.0.0', port=port)