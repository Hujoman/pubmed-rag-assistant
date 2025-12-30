"""
Модуль для создания embeddings и работы с векторной базой данных ChromaDB
"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
from config import EMBEDDING_MODEL, TOP_K, SIMILARITY_THRESHOLD
import os


class EmbeddingManager:
    """
    Класс для управления embeddings и векторной базой данных
    """
    
    def __init__(self, collection_name: str = "pubmed_articles", 
                 persist_directory: str = "./chroma_db"):
        """
        Инициализация менеджера embeddings
        
        Args:
            collection_name: Название коллекции в ChromaDB
            persist_directory: Директория для хранения базы данных
        """
        print("🔧 Инициализация EmbeddingManager...")
        
        # Загружаем модель для embeddings
        print(f"📥 Загрузка модели: {EMBEDDING_MODEL}")
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        
        # Создаем/подключаемся к ChromaDB
        print(f"💾 Подключение к ChromaDB: {persist_directory}")
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Получаем или создаем коллекцию с cosine similarity
        try:
            self.collection = self.client.get_collection(name=collection_name)
            print(f"✅ Коллекция '{collection_name}' загружена ({self.collection.count()} документов)")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "PubMed medical articles chunks",
                         "hnsw:space": "cosine"}  # Используем cosine similarity
            )
            print(f"✅ Создана новая коллекция '{collection_name}'")
    
    def create_embedding(self, text: str) -> List[float]:
        """
        Создает embedding для текста
        
        Args:
            text: Текст для векторизации
            
        Returns:
            Вектор (список чисел)
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def add_chunks(self, chunks: List[Dict], article_metadata: Dict = None):
        """
        Добавляет chunks в векторную базу данных
        
        Args:
            chunks: Список chunks от chunker.create_chunks()
            article_metadata: Метаданные статьи (PMID, title, authors, etc.)
        """
        if not chunks:
            print("⚠️ Нет chunks для добавления")
            return
        
        print(f"\n📝 Добавление {len(chunks)} chunks в базу данных...")
        
        # Подготавливаем данные для ChromaDB
        ids = []
        embeddings = []
        documents = []
        metadatas = []
        
        for chunk in chunks:
            # Уникальный ID для каждого chunk
            chunk_id = f"chunk_{chunk['id']}"
            if article_metadata and 'pmid' in article_metadata:
                chunk_id = f"{article_metadata['pmid']}_{chunk_id}"
            
            # Создаем embedding
            print(f"  ⏳ Обработка chunk {chunk['id']} ({chunk['word_count']} слов)...", end='\r')
            embedding = self.create_embedding(chunk['text'])
            
            # Собираем метаданные
            metadata = {
                'chunk_id': chunk['id'],
                'word_count': chunk['word_count'],
                'sentence_count': chunk['sentence_count']
            }
            
            # Добавляем метаданные статьи если есть
            if article_metadata:
                # ChromaDB не поддерживает списки в метаданных, конвертируем в строку
                for key, value in article_metadata.items():
                    if isinstance(value, list):
                        metadata[key] = ', '.join(str(v) for v in value)
                    else:
                        metadata[key] = str(value)
            
            ids.append(chunk_id)
            embeddings.append(embedding)
            documents.append(chunk['text'])
            metadatas.append(metadata)
        
        # Добавляем все в ChromaDB одним запросом
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )
        
        print(f"\n✅ Добавлено {len(chunks)} chunks. Всего в базе: {self.collection.count()}")
    
    def search(self, query: str, n_results: int = TOP_K, 
               filter_metadata: Optional[Dict] = None) -> List[Dict]:
        """
        Ищет похожие chunks по запросу
        
        Args:
            query: Поисковый запрос
            n_results: Количество результатов
            filter_metadata: Фильтр по метаданным (например, {'category': 'diabetes'})
            
        Returns:
            Список найденных chunks с метаданными и similarity scores
        """
        print(f"\n🔍 Поиск: '{query}'")
        
        # Создаем embedding для запроса
        query_embedding = self.create_embedding(query)
        
        # Выполняем поиск
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata if filter_metadata else None
        )
        
        # Форматируем результаты
        formatted_results = []
        
        if results['ids'][0]:
            for i, chunk_id in enumerate(results['ids'][0]):
                distance = results['distances'][0][i]
                # Для cosine distance: similarity = 1 - distance
                similarity = 1 - distance
                
                result = {
                    'id': chunk_id,
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'similarity': round(similarity, 3)
                }
                
                formatted_results.append(result)
            
            print(f"✅ Найдено {len(formatted_results)} результатов")
        else:
            print("❌ Ничего не найдено")
        
        return formatted_results
    
    def get_stats(self) -> Dict:
        """
        Возвращает статистику базы данных
        
        Returns:
            Словарь со статистикой
        """
        count = self.collection.count()
        
        return {
            'total_chunks': count,
            'collection_name': self.collection.name,
            'embedding_model': EMBEDDING_MODEL,
            'embedding_dimension': len(self.create_embedding("test"))
        }
    
    def clear_collection(self):
        """
        Очищает коллекцию (удаляет все документы)
        """
        print("⚠️ Очистка коллекции...")
        collection_name = self.collection.name
        self.client.delete_collection(name=collection_name)
        self.collection = self.client.create_collection(
            name=collection_name,
            metadata={"description": "PubMed medical articles chunks",
                     "hnsw:space": "cosine"}
        )
        print("✅ Коллекция очищена")