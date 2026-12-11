"""
cli.py — Clean Menu-Driven Console Interface (CLI) for the Restaurant Ordering System.

Demonstrates:
- Task 4: Simple, clear menu-driven console interface.
- Task 5: Explicit while loop keeping menu running until Exit, if/elif/else
          branching for menu choices, and for loops iterating stored objects.
- Task 6: Safe input handling without crashing on invalid types or empty values.
"""

from __future__ import annotations

from typing import List, Tuple

from models import BeverageItem, Customer, DessertItem, FoodItem, MenuItem
from restaurant import Restaurant


def _prompt_non_empty(prompt: str) -> str:
    """Read a non-empty string from the console."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  [!] Input cannot be empty. Please try again.")


def _prompt_int(prompt: str, min_val: int = 0, max_val: int = 10_000) -> int:
    """Safely read an integer within [min_val, max_val]."""
    while True:
        raw = input(prompt).strip()
        try:
            num = int(raw)
            if num < min_val or num > max_val:
                print(f"  [!] Please enter a whole number between {min_val} and {max_val}.")
                continue
            return num
        except ValueError:
            print("  [!] Invalid number. Please enter digits only.")


def _prompt_float(prompt: str, min_val: float = 0.01) -> float:
    """Safely read a floating-point number >= min_val."""
    while True:
        raw = input(prompt).strip()
        try:
            num = float(raw)
            if num < min_val:
                print(f"  [!] Value must be at least {min_val:.2f}.")
                continue
            return num
        except ValueError:
            print("  [!] Invalid price. Please enter a numeric value (e.g. 12.50).")


def _display_menu_items(items: List[MenuItem]) -> None:
    """Display menu items cleanly using a for loop."""
    if not items:
        print("  (No menu items found.)")
        return
    print("\n  ID     | Name                           | Type         | Final Price | Stock | Details")
    print("  " + "-" * 96)
    for item in items:
        status_note = item.describe() if item.available else "UNAVAILABLE"
        print(
            f"  {item.item_id:<6} | {item.name:<30} | {type(item).__name__:<12} | "
            f"${item.calculate_price():>9.2f} | {item.stock:>5} | {status_note}"
        )


def _handle_add_menu_item(restaurant: Restaurant) -> None:
    print("\n--- Add New Menu Item ---")
    print("  1. FoodItem (kitchen dish)")
    print("  2. BeverageItem (drink)")
    print("  3. DessertItem (pastry/dessert)")
    kind = _prompt_int("Select item type (1-3): ", 1, 3)

    item_id = _prompt_non_empty("Enter Item ID (e.g. F105): ")
    name = _prompt_non_empty("Enter Item Name: ")
    price = _prompt_float("Enter Base Price ($): ", 0.01)
    stock = _prompt_int("Enter Initial Stock Quantity: ", 0, 1000)

    try:
        if kind == 1:
            prep = _prompt_int("Prep time (minutes): ", 1, 180)
            veg_ans = _prompt_non_empty("Is it vegetarian? (y/n): ").lower()
            spice = _prompt_non_empty("Spice level (Mild/Medium/Hot): ")
            new_item: MenuItem = FoodItem(
                item_id, name, price, stock, prep, veg_ans.startswith("y"), spice
            )
        elif kind == 2:
            size = _prompt_non_empty("Serving size (Small/Medium/Large): ")
            iced_ans = _prompt_non_empty("Served iced? (y/n): ").lower()
            new_item = BeverageItem(item_id, name, price, stock, size, iced_ans.startswith("y"))
        else:
            calories = _prompt_int("Calories (kcal): ", 0, 5000)
            gf_ans = _prompt_non_empty("Gluten-free? (y/n): ").lower()
            new_item = DessertItem(item_id, name, price, stock, calories, gf_ans.startswith("y"))

        restaurant.add_menu_item(new_item)
        print(f"  [OK] Added: {new_item}")
    except (ValueError, TypeError) as err:
        print(f"  [Error] Could not add item: {err}")


def _handle_update_menu_item(restaurant: Restaurant) -> None:
    print("\n--- Update Menu Item ---")
    item_id = _prompt_non_empty("Enter Item ID to update: ")
    item = restaurant.find_menu_item_by_id(item_id)
    if item is None:
        print(f"  [Error] Item '{item_id}' not found.")
        return

    print(f"  Current: {item}")
    new_name = input("New Name (leave blank to keep current): ").strip()
    new_price_raw = input("New Base Price (leave blank to keep current): ").strip()
    new_stock_raw = input("New Stock (leave blank to keep current): ").strip()
    avail_raw = input("Available? (y/n, leave blank to keep current): ").strip().lower()

    try:
        name_val = new_name if new_name else None
        price_val = float(new_price_raw) if new_price_raw else None
        stock_val = int(new_stock_raw) if new_stock_raw else None
        avail_val = (
            True if avail_raw == "y" else (False if avail_raw == "n" else None)
        )
        updated = restaurant.update_menu_item(
            item_id, name=name_val, base_price=price_val, stock=stock_val, available=avail_val
        )
        print(f"  [OK] Updated: {updated}")
    except ValueError as err:
        print(f"  [Error] Update failed: {err}")


def _handle_place_order(restaurant: Restaurant) -> None:
    print("\n--- Place New Order ---")
    print("Existing Customers:")
    for cust in restaurant.customers:
        print(f"  {cust}")

    use_existing = _prompt_non_empty("Use existing Customer ID or type NEW: ")
    if use_existing.upper() == "NEW":
        cname = _prompt_non_empty("Customer Name: ")
        cphone = _prompt_non_empty("Phone Number: ")
        try:
            cid = restaurant.generate_customer_id()
            customer = Customer(cid, cname, cphone)
            restaurant.add_customer(customer)
            print(f"  [OK] Registered {customer}")
        except ValueError as err:
            print(f"  [Error] {err}")
            return
    else:
        cid = use_existing.upper()

    table_num = _prompt_int("Table Number (0 for Takeaway, 1-50 for Dine-in): ", 0, 50)
    _display_menu_items(restaurant.menu_items)

    cart: List[Tuple[str, int]] = []
    while True:
        item_id = input("\nEnter Menu Item ID to add (or DONE to checkout): ").strip()
        if item_id.upper() == "DONE":
            break
        if not item_id:
            print("  [!] Please enter an Item ID or DONE.")
            continue
        qty = _prompt_int("Quantity: ", 1, 100)
        cart.append((item_id, qty))

    try:
        order = restaurant.place_and_confirm_order(cid, table_num, cart)
        print("\n  [OK] Order Confirmed!")
        print(f"  {order}")
        for line in order.items:
            print(f"     - {line}")
        if order.discount_applied > 0:
            print(f"     VIP Loyalty Discount: -${order.discount_applied:.2f}")
        print(f"     Total Paid: ${order.calculate_total():.2f}")
    except (ValueError, TypeError) as err:
        print(f"  [Business Rule Error] {err}")


def run_cli(restaurant: Restaurant) -> None:
    """Run the menu-driven console interface until the user chooses Exit."""
    running = True
    while running:
        print("\n" + "=" * 56)
        print(f"  {restaurant.name} — Restaurant Ordering System (CLI)")
        print("=" * 56)
        print("  1. Display All Menu Items")
        print("  2. Add New Menu Item")
        print("  3. Search Menu Items (ID or Name)")
        print("  4. Update Menu Item")
        print("  5. Delete Menu Item")
        print("  6. Place & Confirm Order (Business Rules Demo)")
        print("  7. View All Orders / Cancel Order")
        print("  8. Polymorphism Report (calculate_price & describe)")
        print("  0. Exit")

        choice = input("\nChoose an option (0-8): ").strip()

        if choice == "1":
            _display_menu_items(restaurant.menu_items)
        elif choice == "2":
            _handle_add_menu_item(restaurant)
        elif choice == "3":
            keyword = _prompt_non_empty("Search keyword (ID or name): ")
            matches = restaurant.search_menu_items(keyword)
            _display_menu_items(matches)
        elif choice == "4":
            _handle_update_menu_item(restaurant)
        elif choice == "5":
            target_id = _prompt_non_empty("Enter Item ID to delete: ")
            try:
                removed = restaurant.delete_menu_item(target_id)
                print(f"  [OK] Deleted '{removed.name}' ({removed.item_id}).")
            except ValueError as err:
                print(f"  [Error] {err}")
        elif choice == "6":
            _handle_place_order(restaurant)
        elif choice == "7":
            if not restaurant.orders:
                print("  (No orders placed yet.)")
            else:
                print("\n--- Orders ---")
                for order in restaurant.orders:
                    print(f"  {order}")
                action = input("\nEnter Order ID to cancel (or press Enter to go back): ").strip()
                if action:
                    try:
                        cancelled = restaurant.cancel_order(action)
                        print(f"  [OK] {cancelled.order_id} is now {cancelled.status}.")
                    except ValueError as err:
                        print(f"  [Business Rule Error] {err}")
        elif choice == "8":
            print("\n--- Polymorphism Demo: Single list[MenuItem] Loop ---")
            for row in restaurant.get_polymorphic_price_report():
                print(
                    f"  {row['item_id']} | {row['class_name']:<12} | Base {row['base_price']} "
                    f"({row['pricing_rule']}) -> {row['final_price']} | {row['description']}"
                )
        elif choice == "0":
            print("  Thank you for using Atelier Bistro. Goodbye!")
            running = False
        else:
            print("  [!] Invalid menu choice. Please choose between 0 and 8.")

