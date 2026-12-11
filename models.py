"""
models.py — Core Object-Oriented Entities for the Restaurant Ordering System.

Demonstrates:
- Task 1: Meaningful entities (MenuItem, FoodItem, BeverageItem, DessertItem,
          Customer, OrderItem, Order) and class relationships.
- Task 2: Encapsulation using protected attributes (_attr) with @property
          getters/setters and constructor validation so objects start valid.
- Task 3: Inheritance (FoodItem, BeverageItem, DessertItem -> MenuItem) and
          Polymorphism via overridden calculate_price() and describe() methods.
"""

from __future__ import annotations

from datetime import datetime
from typing import List


class MenuItem:
    """Base entity representing any purchasable item on the restaurant menu."""

    def __init__(
        self,
        item_id: str,
        name: str,
        base_price: float,
        stock: int,
        available: bool = True,
        category: str = "General",
    ) -> None:
        """Initialize a MenuItem in a valid state using validated setters."""
        self.item_id = item_id
        self.name = name
        self.base_price = base_price
        self.stock = stock
        self.available = available
        self._category = category.strip() or "General"

    # --- Encapsulation: Protected attributes exposed via @property getters/setters ---

    @property
    def item_id(self) -> str:
        return self._item_id

    @item_id.setter
    def item_id(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Item ID cannot be empty.")
        self._item_id = value.strip().upper()

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Item name cannot be empty.")
        self._name = value.strip()

    @property
    def base_price(self) -> float:
        return self._base_price

    @base_price.setter
    def base_price(self, value: float) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Price must be a valid number.")
        if value <= 0:
            raise ValueError("Price must be greater than zero.")
        self._base_price = round(float(value), 2)

    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Stock quantity must be a whole number.")
        if value < 0:
            raise ValueError("Stock quantity cannot be negative.")
        self._stock = value

    @property
    def available(self) -> bool:
        return self._available

    @available.setter
    def available(self, value: bool) -> None:
        self._available = bool(value)

    @property
    def category(self) -> str:
        return self._category

    # --- Domain operations ---

    def is_orderable(self, quantity: int = 1) -> bool:
        """Return True if the item is enabled and has enough stock."""
        return self._available and quantity > 0 and self._stock >= quantity

    def reduce_stock(self, quantity: int) -> None:
        """Deduct ordered quantity from stock after enforcing stock rules."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")
        if not self._available:
            raise ValueError(f"'{self._name}' is currently unavailable.")
        if quantity > self._stock:
            raise ValueError(
                f"Insufficient stock for '{self._name}': requested {quantity}, only {self._stock} left."
            )
        self._stock -= quantity

    def restock(self, quantity: int) -> None:
        """Increase item stock by a positive amount."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Restock quantity must be a positive whole number.")
        self._stock += quantity

    # --- Polymorphic operations (overridden in subclasses) ---

    def calculate_price(self) -> float:
        """Return the effective selling price for this menu item."""
        return self._base_price

    def get_pricing_note(self) -> str:
        """Return a short human-readable note on how final price is computed."""
        return "Standard price"

    def describe(self) -> str:
        """Return a concise description of this menu item."""
        return f"{self._name} ({self._category}) — ${self.calculate_price():.2f}"

    def __str__(self) -> str:
        status = "Available" if self._available and self._stock > 0 else "Unavailable"
        return (
            f"[{self._item_id}] {self._name} ({self._category}) | "
            f"Base: ${self._base_price:.2f} | Final: ${self.calculate_price():.2f} | "
            f"Stock: {self._stock} | {status}"
        )


class FoodItem(MenuItem):
    """Specialised menu item representing freshly prepared kitchen dishes."""

    VALID_SPICE_LEVELS = ("Mild", "Medium", "Hot")
    KITCHEN_PREP_FEE = 1.50

    def __init__(
        self,
        item_id: str,
        name: str,
        base_price: float,
        stock: int,
        prep_time_mins: int = 15,
        is_vegetarian: bool = False,
        spice_level: str = "Mild",
        available: bool = True,
    ) -> None:
        super().__init__(
            item_id=item_id,
            name=name,
            base_price=base_price,
            stock=stock,
            available=available,
            category="Food",
        )
        self.prep_time_mins = prep_time_mins
        self.is_vegetarian = is_vegetarian
        self.spice_level = spice_level

    @property
    def prep_time_mins(self) -> int:
        return self._prep_time_mins

    @prep_time_mins.setter
    def prep_time_mins(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("Preparation time must be a positive number of minutes.")
        self._prep_time_mins = value

    @property
    def is_vegetarian(self) -> bool:
        return self._is_vegetarian

    @is_vegetarian.setter
    def is_vegetarian(self, value: bool) -> None:
        self._is_vegetarian = bool(value)

    @property
    def spice_level(self) -> str:
        return self._spice_level

    @spice_level.setter
    def spice_level(self, value: str) -> None:
        cleaned = str(value).strip().title()
        if cleaned not in self.VALID_SPICE_LEVELS:
            raise ValueError(
                f"Spice level must be one of: {', '.join(self.VALID_SPICE_LEVELS)}."
            )
        self._spice_level = cleaned

    def calculate_price(self) -> float:
        """Food items include a flat $1.50 kitchen preparation & eco-packaging fee."""
        return round(self._base_price + self.KITCHEN_PREP_FEE, 2)

    def get_pricing_note(self) -> str:
        return f"+${self.KITCHEN_PREP_FEE:.2f} kitchen prep"

    def describe(self) -> str:
        diet_tag = "Vegetarian" if self._is_vegetarian else "Chef Classic"
        return f"{self._prep_time_mins} min prep • {self._spice_level} spice • {diet_tag}"


class BeverageItem(MenuItem):
    """Specialised menu item representing drinks priced by serving size."""

    SIZE_MULTIPLIERS = {
        "Small": 1.00,
        "Medium": 1.25,
        "Large": 1.50,
    }

    def __init__(
        self,
        item_id: str,
        name: str,
        base_price: float,
        stock: int,
        size: str = "Medium",
        is_iced: bool = True,
        available: bool = True,
    ) -> None:
        super().__init__(
            item_id=item_id,
            name=name,
            base_price=base_price,
            stock=stock,
            available=available,
            category="Beverage",
        )
        self.size = size
        self.is_iced = is_iced

    @property
    def size(self) -> str:
        return self._size

    @size.setter
    def size(self, value: str) -> None:
        cleaned = str(value).strip().title()
        if cleaned not in self.SIZE_MULTIPLIERS:
            raise ValueError("Beverage size must be Small, Medium, or Large.")
        self._size = cleaned

    @property
    def is_iced(self) -> bool:
        return self._is_iced

    @is_iced.setter
    def is_iced(self, value: bool) -> None:
        self._is_iced = bool(value)

    def calculate_price(self) -> float:
        """Beverages scale base price according to cup size (1.0x / 1.25x / 1.5x)."""
        multiplier = self.SIZE_MULTIPLIERS[self._size]
        return round(self._base_price * multiplier, 2)

    def get_pricing_note(self) -> str:
        multiplier = self.SIZE_MULTIPLIERS[self._size]
        return f"{self._size} size ({multiplier:.2f}x)"

    def describe(self) -> str:
        temp_label = "Iced" if self._is_iced else "Hot"
        return f"{self._size} cup • Served {temp_label}"


class DessertItem(MenuItem):
    """Specialised menu item representing desserts with artisanal finish fee."""

    PASTRY_FINISH_RATE = 0.10  # 10% pastry garnish and gift-box finish

    def __init__(
        self,
        item_id: str,
        name: str,
        base_price: float,
        stock: int,
        calories: int = 320,
        is_gluten_free: bool = False,
        available: bool = True,
    ) -> None:
        super().__init__(
            item_id=item_id,
            name=name,
            base_price=base_price,
            stock=stock,
            available=available,
            category="Dessert",
        )
        self.calories = calories
        self.is_gluten_free = is_gluten_free

    @property
    def calories(self) -> int:
        return self._calories

    @calories.setter
    def calories(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Calories must be a non-negative whole number.")
        self._calories = value

    @property
    def is_gluten_free(self) -> bool:
        return self._is_gluten_free

    @is_gluten_free.setter
    def is_gluten_free(self, value: bool) -> None:
        self._is_gluten_free = bool(value)

    def calculate_price(self) -> float:
        """Desserts add a 10% artisanal plating & pastry box finish."""
        return round(self._base_price * (1.0 + self.PASTRY_FINISH_RATE), 2)

    def get_pricing_note(self) -> str:
        return "+10% pastry finish"

    def describe(self) -> str:
        gf_tag = "Gluten-Free" if self._is_gluten_free else "Signature Pastry"
        return f"{self._calories} kcal • {gf_tag}"


class Customer:
    """Entity representing a restaurant customer and their loyalty profile."""

    VIP_THRESHOLD = 50
    VIP_DISCOUNT_RATE = 0.10  # 10% discount for VIP guests

    def __init__(
        self,
        customer_id: str,
        name: str,
        phone: str,
        loyalty_points: int = 0,
    ) -> None:
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.loyalty_points = loyalty_points

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Customer ID cannot be empty.")
        self._customer_id = value.strip().upper()

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Customer name cannot be empty.")
        self._name = value.strip()

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        if not isinstance(value, str) or len(value.strip()) < 7:
            raise ValueError("Phone number must be at least 7 characters.")
        self._phone = value.strip()

    @property
    def loyalty_points(self) -> int:
        return self._loyalty_points

    @loyalty_points.setter
    def loyalty_points(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("Loyalty points cannot be negative.")
        self._loyalty_points = value

    def qualifies_for_vip_discount(self) -> bool:
        """Return True when customer has enough points for the 10% VIP discount."""
        return self._loyalty_points >= self.VIP_THRESHOLD

    def add_loyalty_points(self, amount_spent: float) -> int:
        """Award 1 loyalty point for every $5 spent and return points earned."""
        if amount_spent <= 0:
            return 0
        earned = max(1, int(amount_spent // 5))
        self._loyalty_points += earned
        return earned

    def __str__(self) -> str:
        tier = "VIP" if self.qualifies_for_vip_discount() else "Member"
        return f"[{self._customer_id}] {self._name} ({self._phone}) — {self._loyalty_points} pts ({tier})"


class OrderItem:
    """Line item pairing a MenuItem object with an ordered quantity."""

    def __init__(self, menu_item: MenuItem, quantity: int) -> None:
        if not isinstance(menu_item, MenuItem):
            raise TypeError("menu_item must be a MenuItem instance.")
        self._menu_item = menu_item
        self.quantity = quantity
        # Snapshot polymorphic unit price at the time of ordering
        self._unit_price = menu_item.calculate_price()

    @property
    def menu_item(self) -> MenuItem:
        return self._menu_item

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError("Order quantity must be at least 1.")
        self._quantity = value

    @property
    def unit_price(self) -> float:
        return self._unit_price

    def get_subtotal(self) -> float:
        """Calculate line subtotal using polymorphic MenuItem.calculate_price()."""
        return round(self._menu_item.calculate_price() * self._quantity, 2)

    def __str__(self) -> str:
        return (
            f"{self._menu_item.name} x{self._quantity} @ "
            f"${self._menu_item.calculate_price():.2f} = ${self.get_subtotal():.2f}"
        )


class Order:
    """Entity representing a customer's restaurant order and lifecycle state."""

    VALID_STATUSES = ("Pending", "Confirmed", "Completed", "Cancelled")

    def __init__(
        self,
        order_id: str,
        customer: Customer,
        table_number: int = 1,
        created_at: str | None = None,
    ) -> None:
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("Order ID cannot be empty.")
        if not isinstance(customer, Customer):
            raise TypeError("Order must belong to a valid Customer.")

        self._order_id = order_id.strip().upper()
        self._customer = customer
        self.table_number = table_number
        self._items: List[OrderItem] = []
        self._status = "Pending"
        self._created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M")
        self._discount_applied = 0.0
        self._points_earned = 0

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def customer(self) -> Customer:
        return self._customer

    @property
    def table_number(self) -> int:
        return self._table_number

    @table_number.setter
    def table_number(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 50:
            raise ValueError("Table number must be between 0 (Takeaway) and 50.")
        self._table_number = value

    @property
    def items(self) -> List[OrderItem]:
        return list(self._items)

    @property
    def status(self) -> str:
        return self._status

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    def discount_applied(self) -> float:
        return self._discount_applied

    @property
    def points_earned(self) -> int:
        return self._points_earned

    def add_item(self, menu_item: MenuItem, quantity: int) -> None:
        """Add or increment a MenuItem in this order while enforcing stock rules."""
        if self._status != "Pending":
            raise ValueError(f"Cannot modify an order that is already {self._status}.")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive whole number.")
        if not menu_item.available:
            raise ValueError(f"Item '{menu_item.name}' is currently unavailable.")

        existing_item = None
        for line in self._items:
            if line.menu_item.item_id == menu_item.item_id:
                existing_item = line
                break

        total_requested = quantity + (existing_item.quantity if existing_item else 0)
        if total_requested > menu_item.stock:
            raise ValueError(
                f"Insufficient stock for '{menu_item.name}': requested {total_requested}, "
                f"only {menu_item.stock} available."
            )

        if existing_item is not None:
            existing_item.quantity = total_requested
        else:
            self._items.append(OrderItem(menu_item, quantity))

    def remove_item(self, item_id: str) -> bool:
        """Remove an item from a pending order by its MenuItem ID."""
        if self._status != "Pending":
            raise ValueError(f"Cannot modify an order that is already {self._status}.")
        target_id = item_id.strip().upper()
        for index, line in enumerate(self._items):
            if line.menu_item.item_id == target_id:
                del self._items[index]
                return True
        return False

    def calculate_subtotal(self) -> float:
        """Sum all line subtotals using a for loop over OrderItem objects."""
        subtotal = 0.0
        for line in self._items:
            subtotal += line.get_subtotal()
        return round(subtotal, 2)

    def calculate_discount(self) -> float:
        """Return 10% VIP loyalty discount if customer qualifies."""
        if self._status in ("Confirmed", "Completed"):
            return self._discount_applied
        if self._customer.qualifies_for_vip_discount():
            return round(self.calculate_subtotal() * Customer.VIP_DISCOUNT_RATE, 2)
        return 0.0

    def calculate_total(self) -> float:
        """Return final payable total after any VIP discount."""
        return round(max(0.0, self.calculate_subtotal() - self.calculate_discount()), 2)

    def confirm_order(self) -> None:
        """
        Confirm the order:
        1. Business Rule: Reject empty orders.
        2. Business Rule: Verify item availability and stock, then deduct stock.
        3. Award loyalty points to the Customer.
        """
        if self._status != "Pending":
            raise ValueError(f"Order {self._order_id} is already {self._status}.")
        if not self._items:
            raise ValueError("Cannot place an empty order. Please add at least one item.")

        # Validate all stock before mutating any MenuItem so failures remain atomic
        for line in self._items:
            if not line.menu_item.available:
                raise ValueError(f"Item '{line.menu_item.name}' is no longer available.")
            if line.quantity > line.menu_item.stock:
                raise ValueError(
                    f"Insufficient stock for '{line.menu_item.name}': "
                    f"requested {line.quantity}, only {line.menu_item.stock} left."
                )

        # Snapshot VIP discount before earning new points on this order
        self._discount_applied = self.calculate_discount()
        final_total = round(max(0.0, self.calculate_subtotal() - self._discount_applied), 2)

        # Deduct stock from each MenuItem object
        for line in self._items:
            line.menu_item.reduce_stock(line.quantity)

        # Award loyalty points to the Customer object
        self._points_earned = self._customer.add_loyalty_points(final_total)
        self._status = "Confirmed"

    def complete_order(self) -> None:
        """Mark a confirmed order as served/completed."""
        if self._status != "Confirmed":
            raise ValueError("Only Confirmed orders can be marked as Completed.")
        self._status = "Completed"

    def cancel_order(self) -> None:
        """
        Cancel a Pending or Confirmed order and restore stock if already confirmed.
        Business Rule: Completed orders cannot be cancelled.
        """
        if self._status == "Completed":
            raise ValueError("Completed orders cannot be cancelled.")
        if self._status == "Cancelled":
            raise ValueError("Order is already cancelled.")

        if self._status == "Confirmed":
            for line in self._items:
                line.menu_item.restock(line.quantity)
            # Revert points earned from this order without dropping below 0
            self._customer.loyalty_points = max(
                0, self._customer.loyalty_points - self._points_earned
            )

        self._status = "Cancelled"

    def table_label(self) -> str:
        return "Takeaway" if self._table_number == 0 else f"Table {self._table_number}"

    def __str__(self) -> str:
        return (
            f"Order {self._order_id} | {self._customer.name} | {self.table_label()} | "
            f"{len(self._items)} line(s) | Total: ${self.calculate_total():.2f} | {self._status}"
        )

