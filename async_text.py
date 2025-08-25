import asyncio
import aiofiles
import chardet
from pathlib import Path
from tabulate import tabulate

async def process_file(file_path):
    try:
        path = Path(file_path)

        if not path.exists():
            return {
                'file_name': Path(file_path).name,
                'full_path': file_path,
                'lines': 'N/A',
                'words': 'N/A',
                'chars': 'N/A',
                'status': 'Файл не существует'
            }
        
        if not path.is_file():
            return {
                'file_name': Path(file_path).name,
                'full_path': file_path,
                'lines': 'N/A',
                'words': 'N/A',
                'chars': 'N/A',
                'status': 'Указанный путь ведет к папке'
            }
        
        async with aiofiles.open(path, 'rb') as file:
            raw_data = await file.read()
            encoding = chardet.detect(raw_data)['encoding']
            
        async with aiofiles.open(path, 'r', encoding=encoding) as file:
            lines = 0
            words = 0
            chars = 0
        
            async for line in file:
                lines += 1
                words += len(line.split())
                chars += len(line)  

            return {
                'file_name': path.name,
                'full_path': str(path),
                'lines': lines,
                'words': words,
                'chars': chars,
                'status': 'Успешно'
            }
    except Exception as e:
        return {
            'file_name': Path(file_path).name,
            'full_path': file_path,
            'lines': 'N/A',
            'words': 'N/A',
            'chars': 'N/A',
            'status': f'{str(e)}'
        }
 
async def main():
    while True:
        print("Добро пожаловать в асинхронный обработчик текстовых файлов!\n")

        input_paths = input("Введите пути к текстовым файлам (разделенные точкой с запятой): ").strip()
        file_paths = [Path(path.strip()) for path in input_paths.split(';') if path.strip()]

        if not file_paths:
            print("Не указаны файлы для обработки.")
            continue  
        
        print("\nОбработка файлов...\n")

        tasks = []
        for path in file_paths:
            tasks.append(asyncio.create_task(process_file(path)))

        results = await asyncio.gather(*tasks)

        table_data = []
        for result in results:
            table_data.append([
                result['file_name'],
                result['lines'],
                result['words'],
                result['chars'],
                result['status']
            ])
        
        headers = ["Имя файла", "Строки", "Слова", "Символы", "Статус"]
        print("\nРезультаты обработки:")
        print(tabulate(table_data, headers=headers, tablefmt="grid", numalign="center"))  

        error_results = [r for r in results if r['status'] != 'Успешно']
        if error_results:
            print("\nПодробная информация об ошибках:")
            for result in error_results:
                print(f"\nФайл: {result['full_path']}")
                print(f"Ошибка: {result['status']}")
                
        another = input("\nОбработать еще файлы? (y/n): ").strip().lower()
        if another != 'y':
            break

if __name__ == "__main__":
    asyncio.run(main())
