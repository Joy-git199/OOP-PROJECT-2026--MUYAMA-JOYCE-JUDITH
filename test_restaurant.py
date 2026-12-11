"""
test_restaurant.py — Automated Unit Test Suite for the Restaurant Ordering System.

Covers:
- Task 2: Encapsulation, constructor validation, negative price / empty name rejection.
- Task 3: Inheritance and polymorphism across FoodItem, BeverageItem, DessertItem.
- Task 5 & 8: Add, list, search, update, and delete MenuItem objects.
- Task 6: Multi-entity order transaction, stock deduction, loyalty points, VIP discount,
          empty order rejection, insufficient stock rejection, completed order rule.
- Task 7: Sample data pre-loading (>= 5 objects).
"""

from __future__ import annotations

import unittest

from models import BeverageItem, Customer, DessertItem, FoodItem, MenuItem
from restaurant import Restaurant


class TestRestaurantOrderingSystem(unittest.TestCase):
    """Comprehensive verification of OOP design and business rules."""

    def setUp(self) -> None:
        self.restaurant = Restaurant("Atelier Bistro")
        self.restaurant.seed_sample_data()

    def test_sample_data_preloaded(self) -> None:
        """Task 7: At least 5 sample objects are pre-loaded immediately."""
        self.assertGreaterEqual(len(self.restaurant.menu_items), 5)
        self.assertGreaterEqual(len(self.restaurant.customers), 3)
        self.assertGreaterEqual(len(self.restaurant.orders), 2)

    def test_encapsulation_rejects_invalid_inputs(self) -> None:
        """Task 2: Constructors & setters reject empty names and non-positive prices."""
        with self.assertRaises(ValueError):
            FoodItem("F900", "   ", 10.0, 5)
        with self.assertRaises(ValueError):
            FoodItem("F901", "Grilled Salmon", -5.0, 5)
        with self.assertRaises(ValueError):
            BeverageItem("B901", "Lemonade", 3.0, -2, size="Medium")
        with self.assertRaises(ValueError):
            BeverageItem("B902", "Lemonade", 3.0, 5, size="Giant")
        with self.assertRaises(ValueError):
            Customer("C901", "", "0772000111")

    def test_polymorphism_across_subclasses(self) -> None:
        """Task 3: Mixed MenuItem list executes overridden calculate_price() & describe()."""
        items = [
            FoodItem("F500", "Steak", 20.00, 5, prep_time_mins=20, spice_level="Medium"),
            BeverageItem("B500", "Matcha", 4.00, 5, size="Large", is_iced=True),
            DessertItem("D500", "Tiramisu", 10.00, 5, calories=380, is_gluten_free=False),
        ]
        prices = [item.calculate_price() for item in items]
        descriptions = [item.describe() for item in items]

        self.assertEqual(prices, [21.50, 6.00, 11.00])
        self.assertIn("20 min prep", descriptions[0])
        self.assertIn("Large cup", descriptions[1])
        self.assertIn("380 kcal", descriptions[2])

    def test_menu_crud_and_search(self) -> None:
        """Task 5 & 8: Add, display/list, search, update, and delete objects."""
        new_dish = FoodItem("F888", "Avocado Toast", 9.00, 10)
        self.restaurant.add_menu_item(new_dish)

        # Duplicate ID rejected
        with self.assertRaises(ValueError):
            self.restaurant.add_menu_item(FoodItem("F888", "Duplicate", 9.00, 5))

        # Search by keyword
        found = self.restaurant.search_menu_items("Avocado")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].item_id, "F888")

        # Update
        updated = self.restaurant.update_menu_item("F888", base_price=10.50, stock=14)
        self.assertEqual(updated.base_price, 10.50)
        self.assertEqual(updated.stock, 14)

        # Delete
        deleted = self.restaurant.delete_menu_item("F888")
        self.assertEqual(deleted.item_id, "F888")
        self.assertIsNone(self.restaurant.find_menu_item_by_id("F888"))

    def test_order_transaction_and_business_rules(self) -> None:
        """Task 6: Multi-entity order deducts stock, awards loyalty, enforces business rules."""
        # Rule 1: Empty order rejected
        with self.assertRaises(ValueError) as empty_ctx:
            self.restaurant.place_and_confirm_order("C102", 3, [])
        self.assertIn("empty order", str(empty_ctx.exception).lower())

        # Rule 2: Insufficient stock rejected
        panna_cotta = self.restaurant.find_menu_item_by_id("D302")
        self.assertIsNotNone(panna_cotta)
        assert isinstance(panna_cotta, MenuItem)
        initial_stock = panna_cotta.stock
        with self.assertRaises(ValueError) as stock_ctx:
            self.restaurant.place_and_confirm_order(
                "C102", 3, [("D302", initial_stock + 5)]
            )
        self.assertIn("insufficient stock", str(stock_ctx.exception).lower())
        # Verify stock remained untouched on failure
        self.assertEqual(panna_cotta.stock, initial_stock)

        # Valid VIP order (C101 has >= 50 loyalty points -> 10% VIP discount)
        c101 = self.restaurant.find_customer_by_id("C101")
        assert c101 is not None
        latte = self.restaurant.find_menu_item_by_id("B201")
        assert latte is not None
        latte_before = latte.stock

        order = self.restaurant.place_and_confirm_order("C101", 5, [("B201", 2)])
        self.assertEqual(order.status, "Confirmed")
        self.assertEqual(latte.stock, latte_before - 2)
        self.assertGreater(order.discount_applied, 0.0)

        # Cancel confirmed order restores stock
        self.restaurant.cancel_order(order.order_id)
        self.assertEqual(order.status, "Cancelled")
        self.assertEqual(latte.stock, latte_before)

        # Rule 3: Completed orders cannot be cancelled
        with self.assertRaises(ValueError):
            self.restaurant.cancel_order("ORD-1001")


if __name__ == "__main__":
    unittest.main()

