# Atelier Bistro — Restaurant Ordering System

**Makerere University | CSC 1102: Structured Programming and Object-Oriented Programming**  
**Practical Exam Project (Python 3)**

## Overview
**Atelier Bistro** is a clean, Apple-inspired Restaurant Ordering System built in Python using **Tkinter** (GUI) and an optional **menu-driven Console Interface (CLI)**. It demonstrates all core OOP concepts covered in CSC 1102 without external dependencies or databases.

## Project Structure
- [`main.py`](main.py) — Entry point with group details header, sample data pre-loading, and GUI/CLI launcher.
- [`models.py`](models.py) — Core OOP entities: `MenuItem` (base class), `FoodItem`, `BeverageItem`, `DessertItem` (specialised subclasses), `Customer`, `OrderItem`, and `Order`.
- [`restaurant.py`](restaurant.py) — `Restaurant` controller managing lists of menu items, customers, and orders, CRUD/search operations, polymorphic pricing report, and multi-entity business rules.
- [`gui.py`](gui.py) — Clean Apple-inspired Tkinter GUI (`Order Counter`, `Menu Catalog`, `Orders & Receipts`, and `Polymorphism Lab`).
- [`cli.py`](cli.py) — Menu-driven console interface (`while` loop, `if/elif/else` branching, `for` loops, and safe input validation).
- [`test_restaurant.py`](test_restaurant.py) — Automated `unittest` suite verifying encapsulation, polymorphism, CRUD, and business rules.

## How to Run
```bash
# Launch the Apple-style GUI (default)
python3 main.py

# Launch the menu-driven Console Interface (CLI)
python3 main.py --cli

# Run the automated unit test suite
python3 -m unittest test_restaurant.py -v
```

## OOP Concepts Demonstrated
1. **Object-Oriented Design**: `MenuItem`, `FoodItem`, `BeverageItem`, `DessertItem`, `Customer`, `OrderItem`, `Order`, and `Restaurant`.
2. **Encapsulation & Validation**: Protected `_attributes` with `@property` getters and setters; constructors validate inputs (rejecting empty names, non-positive prices, negative stock, invalid sizes/spice levels).
3. **Inheritance & Polymorphism**: `FoodItem`, `BeverageItem`, and `DessertItem` inherit from `MenuItem` and override `calculate_price()` and `describe()`. Iterating over one `list[MenuItem]` invokes each subclass's overridden logic dynamically.
4. **Flow Control & Collections**: Python `list` storage with Add, Display, Search, Update, and Delete operations; `while` menu loop, `if/elif/else` dispatch, and `for` iteration.
5. **Business Rules & Multi-Entity Transactions**: `Order` interacts with `Customer` and `MenuItem` objects—rejecting empty orders, unavailable items, or insufficient stock; deducting stock and awarding loyalty points on confirmation; applying 10% VIP discount (`>= 50` pts); and preventing cancellation of completed orders.
