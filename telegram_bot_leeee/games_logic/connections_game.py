import random

CONNECTIONS_DB = [
    {
        "id": 1,
        "words": ["ОПЕРАЦИОННАЯ", "НЕРВНАЯ", "СОЛНЕЧНАЯ"],
        "answer": "СИСТЕМА",
        "difficulty": "Easy",
    },
    {
        "id": 2,
        "words": ["БАНКОВСКАЯ", "СКИДОЧНАЯ", "ИГРАЛЬНАЯ"],
        "answer": "КАРТА",
        "difficulty": "Easy",
    },
    {
        "id": 3,
        "words": ["ЖЕЛЕЗНАЯ", "АВТОМОБИЛЬНАЯ", "КАНАТНАЯ"],
        "answer": "ДОРОГА",
        "difficulty": "Easy",
    },
    {
        "id": 4,
        "words": ["ВЗЛЕТНАЯ", "ЧЕРНАЯ", "БЕЛАЯ"],
        "answer": "ПОЛОСА",
        "difficulty": "Medium",
    },
    {
        "id": 5,
        "words": ["ДВЕРНОЙ", "ГАЕЧНЫЙ", "СКРИПИЧНЫЙ"],
        "answer": "КЛЮЧ",
        "difficulty": "Medium",
    },
    {
        "id": 6,
        "words": ["МОРАЛЬНЫЙ", "ПРОГРАММНЫЙ", "ДРЕСС"],
        "answer": "КОД",
        "difficulty": "Medium",
    },
    {
        "id": 7,
        "words": ["ИСКУССТВЕННЫЙ", "ЭМОЦИОНАЛЬНЫЙ", "ВЫСШИЙ"],
        "answer": "ИНТЕЛЛЕКТ",
        "difficulty": "Hard",
    },
    {
        "id": 8,
        "words": ["ИНФОРМАЦИОННАЯ", "ПОЖАРНАЯ", "ЭКОЛОГИЧЕСКАЯ"],
        "answer": "БЕЗОПАСНОСТЬ",
        "difficulty": "Hard",
    },
    {
        "id": 9,
        "words": ["РАБОЧИЙ", "КРУГЛЫЙ", "ОПЕРАЦИОННЫЙ"],
        "answer": "СТОЛ",
        "difficulty": "Easy",
    },
    {
        "id": 10,
        "words": ["БИНАРНОЕ", "ГЕОЛОГИЧЕСКОЕ", "ГЕНЕАЛОГИЧЕСКОЕ"],
        "answer": "ДЕРЕВО",
        "difficulty": "Hard",
    },
    {
        "id": 11,
        "words": ["СЛЕПАЯ", "СВОБОДНАЯ", "ТРАНЗИТНАЯ"],
        "answer": "ЗОНА",
        "difficulty": "Hard",
    },
    {
        "id": 12,
        "words": ["ЦЕПНАЯ", "ХИМИЧЕСКАЯ", "БУРНАЯ"],
        "answer": "РЕАКЦИЯ",
        "difficulty": "Hard",
    },
    {
        "id": 13,
        "words": ["МАГНИТНОЕ", "МИННОЕ", "ИНФОРМАЦИОННОЕ"],
        "answer": "ПОЛЕ",
        "difficulty": "Hard",
    },
    {
        "id": 14,
        "words": ["ВОЗДУШНАЯ", "ФИНАНСОВАЯ", "КИСЛОРОДНАЯ"],
        "answer": "ПОДУШКА",
        "difficulty": "Hard",
    },
    {
        "id": 15,
        "words": ["СЛУЖЕБНЫЙ", "КУРОРТНЫЙ", "ИСТОРИЧЕСКИЙ"],
        "answer": "РОМАН",
        "difficulty": "Hard",
    },
    {
        "id": 16,
        "words": ["ГЛУХОЙ", "ПРЯМОЙ", "ОСТРЫЙ"],
        "answer": "УГОЛ",
        "difficulty": "Hard",
    },
    {
        "id": 17,
        "words": ["ШКУРНЫЙ", "ЖИВОЙ", "СПОРТИВНЫЙ"],
        "answer": "ИНТЕРЕС",
        "difficulty": "Expert",
    },
    {
        "id": 18,
        "words": ["ОБРАТНАЯ", "РОДСТВЕННАЯ", "СОТОВАЯ"],
        "answer": "СВЯЗЬ",
        "difficulty": "Expert",
    },
    {
        "id": 19,
        "words": ["КРАСНАЯ", "СУРОВАЯ", "АРИАДНИНА"],
        "answer": "НИТЬ",
        "difficulty": "Expert",
    },
    {
        "id": 20,
        "words": ["ЦЕПНАЯ", "ЗУБЧАТАЯ", "АВТОМАТИЧЕСКАЯ"],
        "answer": "ПЕРЕДАЧА",
        "difficulty": "Expert",
    },
    {
        "id": 21,
        "words": ["ТРОЯНСКИЙ", "ЖЕЛЕЗНЫЙ", "МОРСКОЙ"],
        "answer": "КОНЬ",
        "difficulty": "Expert",
    },
    {
        "id": 22,
        "words": ["КАМЕННОЕ", "ЧУТКОЕ", "РАЗБИТОЕ"],
        "answer": "СЕРДЦЕ",
        "difficulty": "Hard",
    },
]


class ConnectionsGameEngine:
    def get_random_task(self) -> dict:
        return random.choice(CONNECTIONS_DB)

    def check_answer(self, task: dict, user_answer: str) -> bool:
        return task["answer"].lower() == user_answer.strip().lower()

    def calculate_score(self, difficulty: str) -> int:
        scores = {"Easy": 100, "Medium": 200, "Hard": 400}
        return scores.get(difficulty, 100)
