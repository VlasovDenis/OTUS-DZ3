import re
from typing import List, Dict

class TextProcessor:
    """Класс для обработки текстов юридических документов"""
    
    def __init__(self, max_tokens=2000):
        self.max_tokens = max_tokens
        
    def clean_text(self, text: str) -> str:
        """Очистка текста от лишних символов"""
        # Удаляем лишние пробелы
        text = re.sub(r'\s+', ' ', text)
        # Удаляем специальные символы (оставляем только нужные)
        text = re.sub(r'[^\w\s\.\,\:\;\(\)\-\"\'\«\»]', ' ', text)
        # Нормализуем пробелы
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def split_into_chunks(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """Разбиение текста на смысловые части (chunking) с перекрытием"""
        words = text.split()
        chunks = []
        
        if len(words) <= chunk_size:
            return [text]
        
        step = chunk_size - overlap
        for i in range(0, len(words), step):
            chunk_words = words[i:i + chunk_size]
            chunks.append(' '.join(chunk_words))
        
        return chunks
    
    def estimate_tokens(self, text: str) -> int:
        """Оценка количества токенов (приблизительно)"""
        return int(len(text.split()) * 1.3)  # Приблизительная оценка
    
    def truncate_text(self, text: str, max_tokens: int = None) -> str:
        """Обрезка текста до максимального количества токенов"""
        if max_tokens is None:
            max_tokens = self.max_tokens
        
        words = text.split()
        estimated_tokens = self.estimate_tokens(text)
        
        if estimated_tokens <= max_tokens:
            return text
        
        # Обрезаем до примерного количества слов
        target_words = int(max_tokens / 1.3)
        truncated = ' '.join(words[:target_words])
        
        print(f"⚠️ Текст обрезан с {len(words)} до {target_words} слов")
        return truncated
    
    def process_document(self, text: str, max_tokens: int = None) -> Dict:
        """Полная обработка документа"""
        # Очищаем текст
        cleaned_text = self.clean_text(text)
        
        # Оцениваем токены
        token_count = self.estimate_tokens(cleaned_text)
        
        # Если текст слишком длинный - разбиваем на чанки
        if token_count > (max_tokens or self.max_tokens):
            chunks = self.split_into_chunks(cleaned_text)
            return {
                'original_text': text[:500] + '...' if len(text) > 500 else text,
                'cleaned_text': cleaned_text,
                'token_count': token_count,
                'is_chunked': True,
                'chunks': chunks,
                'chunk_count': len(chunks)
            }
        
        # Если текст в пределах нормы
        return {
            'original_text': text[:500] + '...' if len(text) > 500 else text,
            'cleaned_text': cleaned_text,
            'token_count': token_count,
            'is_chunked': False,
            'chunks': [cleaned_text],
            'chunk_count': 1
        }
    
    def process_batch(self, documents: List[str], max_tokens: int = None) -> List[Dict]:
        """Обработка пакета документов"""
        results = []
        for i, doc in enumerate(documents):
            print(f"🔄 Обработка документа {i+1}/{len(documents)}")
            result = self.process_document(doc, max_tokens)
            results.append(result)
        return results