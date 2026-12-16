"""
Hoppy Jumpers - UAS Pemrograman Game / Berorientasi Objek
Main entry point.

Dibuat menggunakan Pygame dan aset Kenney Jumper Pack.
Menerapkan konsep Object-Oriented Programming (OOP):
- Inheritance (Pewarisan)
- Polymorphism (Polimorfisme)
- Encapsulation (Enkapsulasi)
- Struktur Data List & File I/O JSON
"""

import sys
from pathlib import Path

# Add source-code folder to sys.path to guarantee clean relative and absolute imports
SOURCE_DIR = Path(__file__).resolve().parent
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from core.game import Game

def main():
    """Main execution function."""
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
