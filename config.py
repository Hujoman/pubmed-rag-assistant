import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# API ключи
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Параметры chunking
CHUNK_SIZE = 200  # слов
CHUNK_OVERLAP = 50  # слов

# Параметры retrieval
TOP_K = 5  # количество chunks для контекста
SIMILARITY_THRESHOLD = 0.6  # минимальная похожесть

# Модели
EMBEDDING_MODEL = "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract"
LLM_MODEL = "llama-3.3-70b-versatile"  # Groq

# Языки
SUPPORTED_LANGUAGES = ["ru", "en"]
DEFAULT_LANGUAGE = "ru"