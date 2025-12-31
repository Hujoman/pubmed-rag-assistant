# 🏥 PubMed RAG Assistant

AI-powered medical literature search using Retrieval-Augmented Generation (RAG)

[![Hugging Face](https://img.shields.io/badge/🤗%20Hugging%20Face-Demo-yellow)](https://huggingface.co/spaces/Hujoman/pubmed-rag-demo)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 🌟 Features

- 🔍 **Semantic Search** through 13,000+ medical research articles from PubMed
- 🤖 **AI-Generated Answers** using Llama 3.3 70B via Groq API
- 📚 **Automatic Citations** with clickable PMID links to PubMed
- 🌐 **Multilingual Support** - Works in English and Russian
- 🎨 **Modern UI** with dark theme and smooth animations
- ⚡ **Fast Retrieval** using ChromaDB vector database

## 🚀 Live Demo

Try it now: **[PubMed RAG Assistant](https://huggingface.co/spaces/Hujoman/pubmed-rag-demo)**

## 🎯 Example Queries

**English:**
- "What are the latest treatments for type 2 diabetes?"
- "How is Alzheimer's disease diagnosed?"
- "What are the side effects of chemotherapy?"

**Russian:**
- "Какие методы лечения диабета 2 типа существуют?"
- "Как диагностируется болезнь Альцгеймера?"
- "Какие побочные эффекты у химиотерапии?"

## 🔬 Tech Stack

### Backend
- **Python 3.9+** - Core language
- **Flask** - Web framework
- **ChromaDB** - Vector database for embeddings
- **Sentence Transformers** - Text embeddings
- **BiomedNLP-PubMedBERT** - Medical domain embeddings model
- **Groq API** - Llama 3.3 70B inference

### Frontend
- **HTML5/CSS3** - Modern responsive design
- **Vanilla JavaScript** - No frameworks, pure performance
- **Custom UI** - Dark medical theme

### Infrastructure
- **Docker** - Containerization
- **Hugging Face Spaces** - Deployment platform
- **Git LFS** - Large file storage for database

## 📊 Architecture
```
User Query (EN/RU)
    ↓
Translation (if RU → EN)
    ↓
BiomedNLP-PubMedBERT Embedding
    ↓
ChromaDB Vector Search (13K+ chunks)
    ↓
Top-K Relevant Articles Retrieval
    ↓
Llama 3.3 70B Answer Generation
    ↓
Response with Citations [PMID: xxxxx]
```

## 🛠️ Local Installation

### Prerequisites
- Python 3.9+
- Groq API Key ([Get one here](https://console.groq.com))

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/Hujoman/pubmed-rag-assistant.git
cd pubmed-rag-assistant
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
```bash
# Create .env file
echo "GROQ_API_KEY=your_api_key_here" > .env
```

5. **Run the application:**
```bash
python app.py
```

6. **Open browser:**
```
http://localhost:7860
```

## 📁 Project Structure
```
pubmed-rag-assistant/
├── app.py                  # Flask application
├── config.py              # Configuration
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── src/
│   ├── rag_chain.py      # RAG pipeline
│   ├── embeddings.py     # Embedding manager
│   ├── chunker.py        # Text chunking
│   └── pubmed_fetcher.py # PubMed API wrapper
├── chroma_db/            # Vector database (Git LFS)
├── templates/
│   └── index.html        # Web interface
└── static/
    ├── css/
    │   └── style.css     # Styling
    └── js/
        └── main.js       # Client-side logic
```

## 🔧 Configuration

Edit `config.py` to customize:
```python
CHUNK_SIZE = 200              # Text chunk size
CHUNK_OVERLAP = 50           # Overlap between chunks
TOP_K = 5                    # Number of results to retrieve
SIMILARITY_THRESHOLD = 0.6   # Minimum similarity score
EMBEDDING_MODEL = "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract"
LLM_MODEL = "llama-3.3-70b-versatile"
```

## 🌐 Deployment

### Hugging Face Spaces

1. Create a new Space on [Hugging Face](https://huggingface.co/new-space)
2. Choose **Docker** SDK
3. Clone and push:
```bash
git clone https://huggingface.co/spaces/YOUR-USERNAME/SPACE-NAME
cd SPACE-NAME
# Copy project files
git add .
git commit -m "Initial commit"
git push
```
4. Add `GROQ_API_KEY` in Space Settings → Repository secrets
5. Factory reboot

### Docker
```bash
docker build -t pubmed-rag .
docker run -p 7860:7860 -e GROQ_API_KEY=your_key pubmed-rag
```

## 📊 Database Statistics

- **Total Documents:** ~13,000 PubMed articles
- **Text Chunks:** ~13,268 embedded chunks
- **Categories:** Diabetes, Cardiology, Oncology, Neurology, Infectious Diseases
- **Vector Dimensions:** 768 (BiomedNLP-PubMedBERT)
- **Database Size:** ~190 MB

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [PubMed](https://pubmed.ncbi.nlm.nih.gov/) for the medical literature database
- [Groq](https://groq.com/) for fast LLM inference
- [Hugging Face](https://huggingface.co/) for hosting
- [ChromaDB](https://www.trychroma.com/) for vector database
- [BiomedNLP](https://huggingface.co/microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract) for medical embeddings

## 📧 Contact

Your Name - [@yourtwitter](https://twitter.com/yourtwitter)

Project Link: [https://github.com/Hujoman/pubmed-rag-assistant](https://github.com/Hujoman/pubmed-rag-assistant)

---

⭐ Star this repo if you find it helpful!

## 📸 Screenshots

### Main Interface
![Main Interface](screenshots/rag1.png)

### English Query Example
![English Query](screenshots/rag2.png)

### Russian Query Example
![Russian Query](screenshots/rag3.png)