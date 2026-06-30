import os
import pandas as pd
from pathlib import Path

class RuLegalNERLoader:
    """Класс для загрузки датасета RuLegalNER из CSV файлов"""
    
    def __init__(self, data_dir="data/RuLegalNER"):
        self.data_dir = Path(data_dir)
        # Определяем соответствие имен файлов и сплитов
        self.file_mapping = {
            'train': 'train.csv',
            'val': 'validation.csv',
            'test': 'test.csv'
        }
        
    def load_files(self):
        """Загрузка всех файлов датасета из CSV"""
        files = {
            'train': [],
            'val': [],
            'test': []
        }
        
        # Проверяем, существует ли папка
        if not self.data_dir.exists():
            print(f" Папка {self.data_dir} не найдена!")
            return files
        
        # Загружаем каждый файл
        for split, filename in self.file_mapping.items():
            file_path = self.data_dir / filename
            if file_path.exists():
                try:
                    # Определяем разделитель: пробуем запятую, если не работает - точку с запятой
                    try:
                        df = pd.read_csv(file_path, encoding='utf-8')
                    except:
                        df = pd.read_csv(file_path, encoding='utf-8', sep=';')
                    
                    # Преобразуем DataFrame в текст для обработки
                    # Можно объединить все колонки в один текст или оставить как есть
                    content = df.to_csv(index=False)
                    
                    files[split].append({
                        'path': str(file_path),
                        'content': content,
                        'name': filename,
                        'dataframe': df  # сохраняем DataFrame для дальнейшей работы
                    })
                    print(f" {split}: загружено {len(df)} записей из {filename}")
                except Exception as e:
                    print(f" Ошибка чтения {file_path}: {e}")
            else:
                print(f" Файл {filename} не найден в {self.data_dir}")
        
        return files
    
    def run(self):
        """Загрузка датасета из локальных CSV файлов"""
        print(" Загрузка датасета из CSV файлов...")
        return self.load_files()