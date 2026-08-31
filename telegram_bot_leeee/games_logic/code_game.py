import random


class CodeGameEngine:
    def __init__(self, length=4, max_attempts=8):
        self.length = length
        self.max_attempts = max_attempts

    def generate_code(self) -> str:
        """Generates a random numerical code as a string."""
        return "".join([str(random.randint(0, 9)) for _ in range(self.length)])

    def check_guess(self, secret_code: str, guess: str) -> tuple[int, int]:
        if len(secret_code) != self.length or len(guess) != self.length:
            raise ValueError(f"Code and guess must be of length {self.length}")

        exact_matches = 0
        partial_matches = 0

        secret_counts = {}
        guess_unmatched = []

        for s, g in zip(secret_code, guess):
            if s == g:
                exact_matches += 1
            else:
                secret_counts[s] = secret_counts.get(s, 0) + 1
                guess_unmatched.append(g)

        for g in guess_unmatched:
            if secret_counts.get(g, 0) > 0:
                partial_matches += 1
                secret_counts[g] -= 1

        return exact_matches, partial_matches

    def calculate_score(self, attempts_used: int, is_win: bool) -> int:
        if not is_win:
            return 0
        base = 1000
        penalty = (attempts_used - 1) * 100
        return max(100, base - penalty)
