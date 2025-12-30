"""
Модуль для разбиения текста на chunks с сохранением целостности предложений
"""
import re
from typing import List, Dict
from config import CHUNK_SIZE, CHUNK_OVERLAP


def split_into_sentences(text: str) -> List[str]:
    """
    Разбивает текст на предложения.
    Учитывает сокращения типа "Dr.", "et al.", "i.e." и т.д.
    
    Args:
        text: Исходный текст
        
    Returns:
        Список предложений
    """
    # Паттерн для разбиения на предложения (учитывает сокращения)
    sentence_pattern = r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|\!)\s'
    sentences = re.split(sentence_pattern, text)
    
    # Убираем пустые строки и лишние пробелы
    sentences = [s.strip() for s in sentences if s.strip()]
    
    return sentences


def count_words(text: str) -> int:
    """
    Подсчитывает количество слов в тексте
    
    Args:
        text: Текст для подсчета
        
    Returns:
        Количество слов
    """
    return len(text.split())


def create_chunks(text: str, chunk_size: int = CHUNK_SIZE, 
                  overlap: int = CHUNK_OVERLAP) -> List[Dict[str, any]]:
    """
    Разбивает текст на chunks с перекрытием, сохраняя целостность предложений.
    
    Args:
        text: Исходный текст
        chunk_size: Целевой размер chunk в словах
        overlap: Размер перекрытия в словах
        
    Returns:
        Список словарей с информацией о каждом chunk
    """
    # Разбиваем на предложения
    sentences = split_into_sentences(text.strip())
    
    if not sentences:
        return []
    
    chunks = []
    current_chunk = []
    current_word_count = 0
    chunk_id = 0
    
    for i, sentence in enumerate(sentences):
        sentence_word_count = count_words(sentence)
        
        # Если добавление предложения не превысит лимит
        if current_word_count + sentence_word_count <= chunk_size:
            current_chunk.append(sentence)
            current_word_count += sentence_word_count
        else:
            # Сохраняем текущий chunk если он не пустой
            if current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    'id': chunk_id,
                    'text': chunk_text,
                    'word_count': current_word_count,
                    'sentence_count': len(current_chunk),
                    'start_sentence': i - len(current_chunk),
                    'end_sentence': i - 1
                })
                chunk_id += 1
            
            # Создаем overlap из последних предложений
            overlap_sentences = []
            overlap_words = 0
            
            if current_chunk and overlap > 0:
                for sent in reversed(current_chunk):
                    sent_words = count_words(sent)
                    if overlap_words + sent_words <= overlap:
                        overlap_sentences.insert(0, sent)
                        overlap_words += sent_words
                    else:
                        break
            
            # Начинаем новый chunk с overlap + текущее предложение
            current_chunk = overlap_sentences + [sentence]
            current_word_count = overlap_words + sentence_word_count
    
    # Добавляем последний chunk
    if current_chunk:
        chunk_text = ' '.join(current_chunk)
        chunks.append({
            'id': chunk_id,
            'text': chunk_text,
            'word_count': current_word_count,
            'sentence_count': len(current_chunk),
            'start_sentence': len(sentences) - len(current_chunk),
            'end_sentence': len(sentences) - 1
        })
    
    return chunks


def print_chunk_stats(chunks: List[Dict[str, any]]) -> None:
    """
    Выводит статистику по созданным chunks
    
    Args:
        chunks: Список chunks
    """
    print(f"\n📊 Статистика chunking:")
    print(f"   Всего chunks: {len(chunks)}")
    
    if chunks:
        total_words = sum(c['word_count'] for c in chunks)
        avg_words = total_words / len(chunks)
        min_words = min(c['word_count'] for c in chunks)
        max_words = max(c['word_count'] for c in chunks)
        
        print(f"   Всего слов: {total_words}")
        print(f"   Среднее слов в chunk: {avg_words:.1f}")
        print(f"   Минимум слов: {min_words}")
        print(f"   Максимум слов: {max_words}")