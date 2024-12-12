import json

class TokenCalculator:
    def __init__(self, file_path):
        self.file_path = file_path

    def calculate_total_tokens(self):
        with open(self.file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        total_tokens = sum(item['tokens'] for item in data)
        return total_tokens

    def reset_tokens(self):
        with open(self.file_path, 'r+', encoding='utf-8') as file:
            data = [{"tokens": 0}]
            file.seek(0)
            json.dump(data, file, ensure_ascii=False, indent=4)
            file.truncate()

if __name__ == "__main__":
    file_path = './app/tokens/tokens_usage.json'
    calculator = TokenCalculator(file_path)
    
    # 计数功能
    total_tokens = calculator.calculate_total_tokens()
    print(f"Total tokens: {total_tokens}")

    # 重置功能
    calculator.reset_tokens()
    print("Tokens have been reset.")