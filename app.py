from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get('question', '').strip()
    
    return jsonify({
        'answer': '🎉 It works! This is a demo. The full RAG system will be added next.',
        'sources': [
            {
                'pmid': '12345678',
                'title': 'Demo Article Title',
                'category': 'demo',
                'similarity': 0.95,
                'text_preview': 'This is a preview of the article text...'
            }
        ],
        'query': question,
        'model': 'demo-mode',
        'error': None
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    return jsonify({'total_chunks': 1000})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 7860))
    print(f"🌐 Server running on port: {port}")
    app.run(debug=False, host='0.0.0.0', port=port)