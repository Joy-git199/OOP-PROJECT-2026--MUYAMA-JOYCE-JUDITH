"""
===============================================================================
MAKERERE UNIVERSITY - COLLEGE OF COMPUTING AND INFORMATION SCIENCES (CoCIS)
CSC 1102: Structured Programming and Object-Oriented Programming
Practical Exam Project: Restaurant Ordering System (Atelier Bistro)
===============================================================================
Student Details (Individual Project):
  - Name           : MUYAMA JOYCE JUDITH
  - Student No.    : 2400724305
  - Reg No.        : 24/U/24305/PSA
  - GitHub Repo    : https://github.com/Joy-git199/OOP-PROJECT-2026--MUYAMA-JOYCE-JUDITH
  - Language       : Python 3 (Tkinter GUI + Menu-Driven Console Interface)
===============================================================================

How to Run:
  - GUI Mode (default): python3 main.py
  - CLI Mode (console): python3 main.py --cli
  - Run Unit Tests    : python3 -m unittest test_restaurant.py -v
"""

from __future__ import annotations

import sys

from cli import run_cli
from gui import RestaurantGUI
from restaurant import Restaurant


def main() -> None:
    """Initialize the Restaurant, pre-load sample objects, and start the UI."""
    restaurant = Restaurant(name="Atelier Bistro")
    restaurant.seed_sample_data()

    if "--cli" in sys.argv:
        run_cli(restaurant)
    else:
        app = RestaurantGUI(restaurant)
        app.run()


if __name__ == "__main__":
    main()

