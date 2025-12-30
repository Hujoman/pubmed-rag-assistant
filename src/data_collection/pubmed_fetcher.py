"""
Модуль для скачивания статей из PubMed
"""
from Bio import Entrez, Medline
import time
import json
from typing import List, Dict
from pathlib import Path


# ВАЖНО: Укажите ваш email для PubMed API
Entrez.email = "your_email@example.com"


class PubMedFetcher:
    """
    Класс для скачивания и обработки статей из PubMed
    """
    
    # Категории с фокусом на REVIEW ARTICLES
    CATEGORIES = {
        'diabetes': [
            '(diabetes mellitus type 2[MeSH]) AND (drug therapy[MeSH]) AND (Review[ptyp])',
            '(diabetes mellitus[MeSH]) AND (treatment[Title]) AND (Review[ptyp])',
            '(type 2 diabetes[Title]) AND (management[Title/Abstract]) AND (Review[ptyp])',
        ],
        'cardiovascular': [
            '(heart failure[MeSH]) AND (drug therapy[MeSH]) AND (Review[ptyp])',
            '(cardiovascular diseases[MeSH]) AND (treatment[Title]) AND (Review[ptyp])',
            '(hypertension[MeSH]) AND (management[Title/Abstract]) AND (Review[ptyp])',
        ],
        'oncology': [
            '(neoplasms[MeSH]) AND (drug therapy[MeSH]) AND (Review[ptyp])',
            '(chemotherapy[Title/Abstract]) AND (cancer[Title]) AND (Review[ptyp])',
            '(cancer treatment[Title]) AND (Review[ptyp])',
        ],
        'neurology': [
            '(alzheimer disease[MeSH]) AND (drug therapy[MeSH]) AND (Review[ptyp])',
            '(parkinson disease[MeSH]) AND (treatment[Title]) AND (Review[ptyp])',
            '(stroke[MeSH]) AND (therapy[Title/Abstract]) AND (Review[ptyp])',
        ],
        'infectious': [
            '(bacterial infections[MeSH]) AND (antibiotic therapy[MeSH]) AND (Review[ptyp])',
            '(pneumonia[MeSH]) AND (treatment[Title]) AND (Review[ptyp])',
            '(sepsis[MeSH]) AND (management[Title/Abstract]) AND (Review[ptyp])',
        ]
    }
    
    def __init__(self, output_dir: str = "./data/pubmed_articles"):
        """
        Args:
            output_dir: Директория для сохранения статей
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def search_pubmed(self, query: str, max_results: int = 200) -> List[str]:
        """
        Ищет статьи в PubMed по запросу
        
        Args:
            query: Поисковый запрос
            max_results: Максимальное количество результатов
            
        Returns:
            Список PubMed IDs (PMIDs)
        """
        print(f"🔍 Поиск: '{query[:60]}...' (макс. {max_results} статей)")
        
        try:
            handle = Entrez.esearch(
                db="pubmed",
                term=query,
                retmax=max_results,
                sort="relevance",
                mindate="2018",  # Статьи с 2018 года
                maxdate="2024"
            )
            record = Entrez.read(handle)
            handle.close()
            
            pmids = record["IdList"]
            print(f"   ✅ Найдено {len(pmids)} статей")
            
            return pmids
            
        except Exception as e:
            print(f"   ❌ Ошибка поиска: {e}")
            return []
    
    def fetch_article_details(self, pmids: List[str], batch_size: int = 50) -> List[Dict]:
        """
        Скачивает детали статей по списку PMIDs
        
        Args:
            pmids: Список PubMed IDs
            batch_size: Размер батча для запросов
            
        Returns:
            Список словарей с информацией о статьях
        """
        articles = []
        
        for i in range(0, len(pmids), batch_size):
            batch = pmids[i:i + batch_size]
            print(f"   📥 Батч {i//batch_size + 1}/{(len(pmids)-1)//batch_size + 1} ({len(batch)} статей)...", end='')
            
            try:
                handle = Entrez.efetch(
                    db="pubmed",
                    id=batch,
                    rettype="medline",
                    retmode="text"
                )
                
                records = Medline.parse(handle)
                batch_articles = 0
                
                for record in records:
                    article = {
                        'pmid': record.get('PMID', ''),
                        'title': record.get('TI', ''),
                        'abstract': record.get('AB', ''),
                        'authors': record.get('AU', []),
                        'journal': record.get('JT', ''),
                        'publication_date': record.get('DP', ''),
                        'mesh_terms': record.get('MH', []),
                    }
                    
                    # Добавляем только если есть abstract
                    if article['abstract'] and len(article['abstract']) > 100:
                        articles.append(article)
                        batch_articles += 1
                
                handle.close()
                print(f" ✅ {batch_articles} с abstracts")
                
                # Пауза между запросами (уважаем сервера NCBI)
                time.sleep(0.4)
                
            except Exception as e:
                print(f" ❌ Ошибка: {e}")
                continue
        
        return articles
    
    def collect_articles_by_category(self, articles_per_category: int = 200) -> Dict[str, List[Dict]]:
        """
        Собирает статьи по всем категориям
        
        Args:
            articles_per_category: Сколько статей скачать на категорию
            
        Returns:
            Словарь {категория: список статей}
        """
        all_articles = {}
        
        for category, queries in self.CATEGORIES.items():
            print(f"\n{'='*70}")
            print(f"📚 Категория: {category.upper()}")
            print(f"{'='*70}")
            
            category_articles = []
            articles_per_query = articles_per_category // len(queries)
            
            for query in queries:
                pmids = self.search_pubmed(query, max_results=articles_per_query)
                
                if pmids:
                    articles = self.fetch_article_details(pmids)
                    
                    for article in articles:
                        article['category'] = category
                    
                    category_articles.extend(articles)
                
                time.sleep(1)
            
            all_articles[category] = category_articles
            print(f"✅ Всего статей в '{category}': {len(category_articles)}")
        
        return all_articles
    
    def save_articles(self, articles_by_category: Dict[str, List[Dict]], 
                     filename: str = "articles.json"):
        """
        Сохраняет статьи в JSON файл
        """
        filepath = self.output_dir / filename
        
        all_articles = []
        for articles in articles_by_category.values():
            all_articles.extend(articles)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(all_articles, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 Сохранено {len(all_articles)} статей в {filepath}")
        print(f"   Размер файла: {filepath.stat().st_size / 1024 / 1024:.1f} MB")
        
        print("\n📊 Статистика по категориям:")
        for category, articles in articles_by_category.items():
            avg_len = sum(len(a['abstract'].split()) for a in articles) / len(articles) if articles else 0
            print(f"  {category:15} {len(articles):4} статей (средняя длина abstract: {avg_len:.0f} слов)")
    
    def load_articles(self, filename: str = "articles.json") -> List[Dict]:
        """
        Загружает статьи из JSON файла
        """
        filepath = self.output_dir / filename
        
        if not filepath.exists():
            print(f"❌ Файл {filepath} не найден!")
            return []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            articles = json.load(f)
        
        print(f"✅ Загружено {len(articles)} статей из {filepath}")
        return articles


if __name__ == "__main__":
    print("🏥 PubMed Article Fetcher")
    print("="*70)
    
    # Email для API
    print("\n📧 ВАЖНО: PubMed требует указать email для использования API")
    email = input("Введите ваш email: ").strip()
    
    if not email or '@' not in email:
        print("❌ Некорректный email!")
        exit(1)
    
    Entrez.email = email
    
    # Настройки
    print("\n⚙️ Настройка сбора данных:")
    print("  Рекомендации:")
    print("  • 200 статей/категория = 1000 статей (~10-15 минут)")
    print("  • 400 статей/категория = 2000 статей (~20-30 минут)")
    print("  • 1000 статей/категория = 5000 статей (~60-90 минут)")
    
    articles_input = input("\nСколько статей на категорию? [200]: ").strip()
    articles_per_cat = int(articles_input) if articles_input else 200
    
    # Создаем fetcher
    fetcher = PubMedFetcher()
    
    # Собираем статьи
    print(f"\n🚀 Начинаем сбор ~{articles_per_cat * 5} статей из 5 категорий...")
    print("⏰ Пожалуйста, подождите...\n")
    
    start_time = time.time()
    
    articles_by_category = fetcher.collect_articles_by_category(
        articles_per_category=articles_per_cat
    )
    
    elapsed = time.time() - start_time
    
    # Сохраняем
    fetcher.save_articles(articles_by_category)
    
    print(f"\n✅ Готово! Время выполнения: {elapsed/60:.1f} минут")
    print("\n💡 Следующий шаг: обработать статьи и загрузить в ChromaDB")
    print("   python load_articles_to_db.py")