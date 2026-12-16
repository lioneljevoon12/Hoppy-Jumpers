"""
Score Manager module for Hoppy Jumpers.
Manages persistent Leaderboard storage, reading, sorting, and writing top 5 high scores
to data/leaderboard.json.
"""

import json
from datetime import datetime
from pathlib import Path
from settings import DATA_DIR

class ScoreManager:
    """
    Kelas untuk mengelola leaderboard skor permainan.
    Menerapkan operasi I/O file JSON dan algoritma pengurutan (Sorting)
    untuk menyimpan 5 skor terbaik secara persisten.
    """
    def __init__(self, filename: str = "leaderboard.json"):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.filepath = DATA_DIR / filename
        self._scores = []
        self.load_scores()

    def get_default_scores(self) -> list:
        """Returns empty default scores list."""
        return []

    def load_scores(self) -> list:
        """Reads scores from JSON file, sorting descending by score."""
        if not self.filepath.exists():
            self._scores = []
            self.save_scores()
            return self._scores

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    self._scores = sorted(data, key=lambda x: x.get("score", 0), reverse=True)[:5]
                else:
                    self._scores = []
                    self.save_scores()
        except Exception:
            self._scores = []
            self.save_scores()

        return self._scores

    def save_scores(self):
        """Saves current top scores to JSON file."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self._scores, f, indent=4)
        except Exception as e:
            print(f"Error saving leaderboard: {e}")

    def is_high_score(self, score: int) -> bool:
        """Checks if a given score qualifies for top 5."""
        if len(self._scores) < 5:
            return True
        return score > self._scores[-1].get("score", 0)

    def add_score(self, name: str, score: int, level: int = 1) -> bool:
        """
        Adds a new score entry, sorts descending, keeps top 5, and writes to disk.
        Returns True if score was placed into the leaderboard.
        """
        clean_name = name.strip()[:12] if name.strip() else "BunnyPlayer"
        new_entry = {
            "name": clean_name,
            "score": int(score),
            "level": int(level),
            "date": datetime.now().strftime("%Y-%m-%d")
        }

        self._scores.append(new_entry)
        # Sorting data structure using standard key
        self._scores.sort(key=lambda item: item["score"], reverse=True)
        self._scores = self._scores[:5]
        self.save_scores()
        return True

    @property
    def scores(self) -> list:
        """Returns read-only copy of current top 5 leaderboard entries."""
        return list(self._scores)
