"""
RAG Chain - полная интеграция поиска и генерации ответов
"""
import sys
sys.path.insert(0, '.')

from src.embeddings import EmbeddingManager
from config import GROQ_API_KEY, LLM_MODEL
from groq import Groq
from typing import List, Dict, Optional


class RAGChain:
    """
    Класс для RAG pipeline: поиск + генерация ответа
    """
    
    SYSTEM_PROMPT = """You are a medical research assistant helping users find information from PubMed articles.

Your task:
1. Analyze the provided article chunks from medical research
2. Answer the user's question based ONLY on information found in these chunks
3. If the chunks don't contain relevant information to answer the question, clearly state: "I don't have enough information in the provided sources to answer this question."
4. Always cite sources using [PMID: xxxxx] format after each statement

Critical Rules:
- NEVER invent, assume, or add information that is not explicitly stated in the provided chunks
- Analyze chunks from all categories (diabetes, cardiovascular, oncology, neurology, infectious) - you decide what's relevant
- If chunks present contradictory information, acknowledge both perspectives and cite both sources
- Respond in the SAME LANGUAGE as the user's question (English or Russian)
- Provide detailed, comprehensive answers when information is available
- When multiple chunks support the same point, cite all relevant PMIDs
- If a chunk is tangentially related but doesn't directly answer the question, don't use it
- Structure your answer clearly with relevant medical terminology

Example response format:
"Based on the provided research, [your answer]. This is supported by studies showing [specific findings] [PMID: xxxxx]. Additionally, [more information] [PMID: yyyyy]."
"""
    
    def __init__(self, collection_name: str = "targeted_test"):
        """
        Инициализация RAG цепочки
        
        Args:
            collection_name: Название коллекции в ChromaDB
        """
        print("🔧 Инициализация RAG Chain...")
        
        # Инициализируем поиск
        self.embedding_manager = EmbeddingManager(collection_name=collection_name)
        
        # Инициализируем LLM
        self.llm_client = Groq(api_key=GROQ_API_KEY)
        
        print(f"✅ RAG Chain готов (база: {self.embedding_manager.collection.count()} chunks)")
    
    def translate_to_english(self, text: str) -> str:
        """
        Переводит текст на английский если он на русском
        Это нужно для поиска, т.к. BiomedNLP-PubMedBERT работает только с английским
        
        Args:
            text: Текст для перевода
            
        Returns:
            Переведённый текст или оригинал если уже на английском
        """
        # Проверяем есть ли кириллица
        has_cyrillic = any(ord(char) >= 0x400 and ord(char) <= 0x4FF for char in text)
        
        if not has_cyrillic:
            return text  # Уже на английском
        
        print(f"🔄 Detected Russian text, translating to English for search...")
        
        try:
            response = self.llm_client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a professional translator. Translate the following medical question from Russian to English. Output ONLY the English translation, nothing else. Keep medical terminology accurate."
                    },
                    {"role": "user", "content": text}
                ],
                temperature=0.3,
                max_tokens=200
            )
            translated = response.choices[0].message.content.strip()
            print(f"✅ Translation: {translated}")
            return translated
        except Exception as e:
            print(f"⚠️ Translation error: {e}, using original text")
            return text
    
    def format_chunks_for_prompt(self, chunks: List[Dict]) -> str:
        """
        Форматирует chunks для отправки в LLM
        
        Args:
            chunks: Список найденных chunks
            
        Returns:
            Отформатированная строка с chunks
        """
        formatted = "=== RETRIEVED MEDICAL ARTICLE CHUNKS ===\n\n"
        
        for i, chunk in enumerate(chunks, 1):
            formatted += f"Chunk {i}:\n"
            formatted += f"PMID: {chunk['metadata'].get('pmid', 'N/A')}\n"
            formatted += f"Title: {chunk['metadata'].get('title', 'N/A')}\n"
            formatted += f"Category: {chunk['metadata'].get('category', 'N/A')}\n"
            formatted += f"Relevance Score: {chunk['similarity']:.3f}\n"
            formatted += f"Content: {chunk['text']}\n"
            formatted += "\n" + "-"*70 + "\n\n"
        
        return formatted
    
    def generate_answer(self, query: str, chunks: List[Dict], 
                       temperature: float = 0.3) -> Dict:
        """
        Генерирует ответ на основе найденных chunks
        
        Args:
            query: Вопрос пользователя (на любом языке)
            chunks: Список найденных chunks
            temperature: Температура для LLM (0.0-1.0, меньше = более строгий)
            
        Returns:
            Словарь с ответом и метаданными
        """
        # Форматируем chunks
        chunks_text = self.format_chunks_for_prompt(chunks)
        
        # Создаем промпт (используем ОРИГИНАЛЬНЫЙ вопрос для правильного языка ответа)
        user_prompt = f"{chunks_text}\n\nUser Question: {query}\n\nProvide a detailed answer based on the chunks above:"
        
        # Отправляем в LLM
        try:
            response = self.llm_client.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=1000
            )
            
            answer = response.choices[0].message.content
            
            return {
                'answer': answer,
                'sources': chunks,
                'model': LLM_MODEL,
                'query': query
            }
            
        except Exception as e:
            return {
                'answer': f"Error generating answer: {str(e)}",
                'sources': chunks,
                'model': LLM_MODEL,
                'query': query
            }
    
    def ask(self, query: str, n_results: int = 10) -> Dict:
        """
        Полный RAG pipeline: поиск + генерация
        
        Args:
            query: Вопрос пользователя (на русском или английском)
            n_results: Количество chunks для retrieval
            
        Returns:
            Словарь с ответом и источниками
        """
        print(f"\n🔍 Original question: {query}")
        
        # НОВОЕ: Переводим вопрос на английский для поиска (если он на русском)
        search_query = self.translate_to_english(query)
        
        print(f"\n🔍 Searching for relevant chunks...")
        
        # 1. Поиск (используем переведённый запрос)
        chunks = self.embedding_manager.search(search_query, n_results=n_results)
        
        if not chunks:
            # Определяем язык для ответа
            has_cyrillic = any(ord(char) >= 0x400 and ord(char) <= 0x4FF for char in query)
            no_info_message = "Я не нашёл релевантной информации в базе данных." if has_cyrillic else "I couldn't find any relevant information in the database."
            
            return {
                'answer': no_info_message,
                'sources': [],
                'model': LLM_MODEL,
                'query': query
            }
        
        print(f"✅ Found {len(chunks)} chunks (similarity: {chunks[0]['similarity']:.3f} - {chunks[-1]['similarity']:.3f})")
        
        # 2. Генерация ответа (используем ОРИГИНАЛЬНЫЙ вопрос, чтобы ответ был на правильном языке)
        print(f"🤖 Generating answer using {LLM_MODEL}...")
        result = self.generate_answer(query, chunks)
        
        print(f"✅ Answer generated")
        
        return result


# Пример использования
if __name__ == "__main__":
    print("🏥 RAG Chain Demo")
    print("="*70)
    
    # Инициализация
    rag = RAGChain(collection_name="pubmed_articles")
    
    # Тестовые вопросы
    test_queries = [
        "What are the treatment options for type 2 diabetes?",
        "How is Alzheimer disease diagnosed?",
        "Какие побочные эффекты у химиотерапии?",
        "Do SGLT2 inhibitors help with heart failure?"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*70}")
        print(f"Question {i}: {query}")
        print(f"{'='*70}")
        
        result = rag.ask(query)
        
        # Показываем что нашлось
        print(f"\n🔬 DEBUG: What the system found:")
        for j, chunk in enumerate(result['sources'][:2], 1):
            print(f"\nChunk {j}:")
            print(f"Text: {chunk['text'][:300]}...")
        
        print(f"\n📝 Answer:\n{result['answer']}")
        
        print(f"\n📚 Sources used:")
        for j, source in enumerate(result['sources'][:3], 1):
            print(f"  {j}. PMID {source['metadata'].get('pmid')} "
                  f"[{source['metadata'].get('category')}] "
                  f"(similarity: {source['similarity']:.3f})")
        
        input("\nPress Enter for next question...")
    
    # Интерактивный режим
    print("\n" + "="*70)
    print("💬 Interactive mode")
    print("="*70)
    
    while True:
        query = input("\n❓ Your question (or 'exit'): ").strip()
        
        if query.lower() in ['exit', 'quit', 'выход']:
            break
        
        if not query:
            continue
        
        result = rag.ask(query)
        
        print(f"\n📝 Answer:\n{result['answer']}")
        print(f"\n📚 Sources: {len(result['sources'])} articles")
    
    print("\n✅ Goodbye!")