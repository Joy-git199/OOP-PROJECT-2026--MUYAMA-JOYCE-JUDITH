"""
restaurant.py — Restaurant Manager / Controller Class.

Demonstrates:
- Task 1: Composition / Aggregation (Restaurant manages MenuItem, Customer, Order lists).
- Task 3: Polymorphism demo method iterating over mixed MenuItem subclasses in one list.
- Task 5 & 8: Storing multiple objects in lists with Add, View/List, Search, Update, Delete.
- Task 6: Multi-entity transactions enforcing business rules with clear errors.
- Task 7: Pre-loading at least five sample objects for immediate demonstration.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from models import (
    BeverageItem,
    Customer,
    DessertItem,
    FoodItem,
    MenuItem,
    Order,
)


class Restaurant:
    """Manages menu items, customers, and orders for the restaurant."""

    def __init__(self, name: str = "Atelier Bistro") -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Restaurant name cannot be empty.")
        self._name = name.strip()
        self._menu_items: List[MenuItem] = []
        self._customers: List[Customer] = []
        self._orders: List[Order] = []
        self._next_order_seq = 1001
        self._next_customer_seq = 101

    @property
    def name(self) -> str:
        return self._name

    @property
    def menu_items(self) -> List[MenuItem]:
        return list(self._menu_items)

    @property
    def customers(self) -> List[Customer]:
        return list(self._customers)

    @property
    def orders(self) -> List[Order]:
        return list(self._orders)

    # ------------------------------------------------------------------
    # Task 7: Pre-load sample data (> 5 objects across all entities)
    # ------------------------------------------------------------------

    def seed_sample_data(self) -> None:
        """Populate the system with realistic sample menu items, customers, and orders."""
        if self._menu_items or self._customers or self._orders:
            return

        sample_items: List[MenuItem] = [
            FoodItem(
                item_id="F101",
                name="Truffle Margherita Pizza",
                base_price=14.50,
                stock=12,
                prep_time_mins=18,
                is_vegetarian=True,
                spice_level="Mild",
            ),
            FoodItem(
                item_id="F102",
                name="Herb-Crusted Grilled Tilapia",
                base_price=17.00,
                stock=8,
                prep_time_mins=22,
                is_vegetarian=False,
                spice_level="Medium",
            ),
            FoodItem(
                item_id="F103",
                name="Spicy Peri-Peri Chicken Bowl",
                base_price=13.00,
                stock=10,
                prep_time_mins=15,
                is_vegetarian=False,
                spice_level="Hot",
            ),
            BeverageItem(
                item_id="B201",
                name="Iced Vanilla Oat Latte",
                base_price=4.80,
                stock=20,
                size="Large",
                is_iced=True,
            ),
            BeverageItem(
                item_id="B202",
                name="Fresh Passionfruit Cooler",
                base_price=4.00,
                stock=15,
                size="Medium",
                is_iced=True,
            ),
            BeverageItem(
                item_id="B203",
                name="Artisan Espresso",
                base_price=3.50,
                stock=25,
                size="Small",
                is_iced=False,
            ),
            DessertItem(
                item_id="D301",
                name="Warm Belgian Chocolate Tart",
                base_price=7.50,
                stock=9,
                calories=410,
                is_gluten_free=False,
            ),
            DessertItem(
                item_id="D302",
                name="Mango Chia Panna Cotta",
                base_price=6.50,
                stock=3,
                calories=240,
                is_gluten_free=True,
            ),
        ]

        for item in sample_items:
            self.add_menu_item(item)

        sample_customers = [
            Customer("C101", "Joyce Muyama", "0772104821", loyalty_points=65),
            Customer("C102", "Daniel Kato", "0701559234", loyalty_points=20),
            Customer("C103", "Grace Namukasa", "0784312098", loyalty_points=10),
        ]
        for customer in sample_customers:
            self.add_customer(customer)

        self._next_customer_seq = 104

        # Seed two historical orders so the Orders tab looks active on launch
        first_order = self.place_and_confirm_order(
            customer_id="C101",
            table_number=4,
            item_quantities=[("F101", 1), ("B201", 1)],
        )
        first_order.complete_order()

        self.place_and_confirm_order(
            customer_id="C102",
            table_number=2,
            item_quantities=[("F103", 1), ("D301", 1)],
        )

    # ------------------------------------------------------------------
    # Menu Item CRUD + Search (Tasks 5 & 8)
    # ------------------------------------------------------------------

    def add_menu_item(self, item: MenuItem) -> None:
        """Add a new MenuItem (or subclass) after checking for duplicate IDs."""
        if not isinstance(item, MenuItem):
            raise TypeError("Only MenuItem or subclass objects can be added.")
        if self.find_menu_item_by_id(item.item_id) is not None:
            raise ValueError(f"Menu item ID '{item.item_id}' already exists.")
        self._menu_items.append(item)

    def find_menu_item_by_id(self, item_id: str) -> Optional[MenuItem]:
        """Search stored MenuItem objects by exact ID using a for loop."""
        target = item_id.strip().upper()
        for item in self._menu_items:
            if item.item_id == target:
                return item
        return None

    def search_menu_items(
        self, query: str = "", category: str = "All"
    ) -> List[MenuItem]:
        """Search menu items by ID or name keyword and optional category filter."""
        cleaned = query.strip().lower()
        cat_filter = category.strip().title()
        results: List[MenuItem] = []

        for item in self._menu_items:
            if cat_filter != "All" and item.category.title() != cat_filter:
                continue
            if not cleaned:
                results.append(item)
            elif cleaned in item.item_id.lower() or cleaned in item.name.lower():
                results.append(item)

        return results

    def update_menu_item(
        self,
        item_id: str,
        name: Optional[str] = None,
        base_price: Optional[float] = None,
        stock: Optional[int] = None,
        available: Optional[bool] = None,
    ) -> MenuItem:
        """Update an existing MenuItem's validated attributes."""
        item = self.find_menu_item_by_id(item_id)
        if item is None:
            raise ValueError(f"Menu item '{item_id}' was not found.")

        if name is not None:
            item.name = name
        if base_price is not None:
            item.base_price = base_price
        if stock is not None:
            item.stock = stock
        if available is not None:
            item.available = available
        return item

    def delete_menu_item(self, item_id: str) -> MenuItem:
        """Delete a MenuItem from the menu list by ID."""
        target = item_id.strip().upper()
        for index, item in enumerate(self._menu_items):
            if item.item_id == target:
                return self._menu_items.pop(index)
        raise ValueError(f"Menu item '{item_id}' was not found.")

    # ------------------------------------------------------------------
    # Task 3: Polymorphism Demonstration
    # ------------------------------------------------------------------

    def get_polymorphic_price_report(self) -> List[Dict[str, str]]:
        """
        Iterate over the single mixed list of FoodItem, BeverageItem, and DessertItem
        objects and invoke overridden calculate_price() and describe() methods.
        """
        report: List[Dict[str, str]] = []
        for item in self._menu_items:
            report.append(
                {
                    "item_id": item.item_id,
                    "name": item.name,
                    "class_name": type(item).__name__,
                    "base_price": f"${item.base_price:.2f}",
                    "pricing_rule": item.get_pricing_note(),
                    "final_price": f"${item.calculate_price():.2f}",
                    "description": item.describe(),
                }
            )
        return report

    # ------------------------------------------------------------------
    # Customer Management
    # ------------------------------------------------------------------

    def generate_customer_id(self) -> str:
        """Generate the next unique Customer ID (e.g., C104)."""
        while self.find_customer_by_id(f"C{self._next_customer_seq}") is not None:
            self._next_customer_seq += 1
        cid = f"C{self._next_customer_seq}"
        self._next_customer_seq += 1
        return cid

    def add_customer(self, customer: Customer) -> None:
        if not isinstance(customer, Customer):
            raise TypeError("Only Customer objects can be added.")
        if self.find_customer_by_id(customer.customer_id) is not None:
            raise ValueError(f"Customer ID '{customer.customer_id}' already exists.")
        self._customers.append(customer)

    def find_customer_by_id(self, customer_id: str) -> Optional[Customer]:
        target = customer_id.strip().upper()
        for customer in self._customers:
            if customer.customer_id == target:
                return customer
        return None

    # ------------------------------------------------------------------
    # Task 6: Multi-Entity Order Transaction & Business Rules
    # ------------------------------------------------------------------

    def generate_order_id(self) -> str:
        """Generate the next sequential Order ID (e.g., ORD-1001)."""
        while self.find_order_by_id(f"ORD-{self._next_order_seq}") is not None:
            self._next_order_seq += 1
        oid = f"ORD-{self._next_order_seq}"
        self._next_order_seq += 1
        return oid

    def find_order_by_id(self, order_id: str) -> Optional[Order]:
        target = order_id.strip().upper()
        for order in self._orders:
            if order.order_id == target:
                return order
        return None

    def place_and_confirm_order(
        self,
        customer_id: str,
        table_number: int,
        item_quantities: List[Tuple[str, int]],
    ) -> Order:
        """
        Execute a multi-entity order transaction between Customer, Order, and MenuItem.
        Enforces business rules:
        - Customer must exist.
        - Order cannot be empty.
        - Every requested item must exist, be available, and have sufficient stock.
        - Stock is deducted and customer loyalty points are updated upon confirmation.
        """
        customer = self.find_customer_by_id(customer_id)
        if customer is None:
            raise ValueError(f"Customer '{customer_id}' was not found.")

        if not item_quantities:
            raise ValueError("Cannot place an empty order. Please add at least one item.")

        order = Order(
            order_id=self.generate_order_id(),
            customer=customer,
            table_number=table_number,
        )

        for item_id, qty in item_quantities:
            menu_item = self.find_menu_item_by_id(item_id)
            if menu_item is None:
                raise ValueError(f"Menu item '{item_id}' does not exist.")
            order.add_item(menu_item, qty)

        order.confirm_order()
        self._orders.append(order)
        return order

    def complete_order(self, order_id: str) -> Order:
        order = self.find_order_by_id(order_id)
        if order is None:
            raise ValueError(f"Order '{order_id}' was not found.")
        order.complete_order()
        return order

    def cancel_order(self, order_id: str) -> Order:
        order = self.find_order_by_id(order_id)
        if order is None:
            raise ValueError(f"Order '{order_id}' was not found.")
        order.cancel_order()
        return order

    def total_revenue(self) -> float:
        """Compute total revenue from active Confirmed and Completed orders."""
        revenue = 0.0
        for order in self._orders:
            if order.status in ("Confirmed", "Completed"):
                revenue += order.calculate_total()
        return round(revenue, 2)

