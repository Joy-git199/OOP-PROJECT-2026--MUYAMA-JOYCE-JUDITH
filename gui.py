"""
gui.py — Clean, Apple-Inspired Tkinter GUI for the Restaurant Ordering System.

Design Aesthetic:
- Signature Apple light canvas (#F5F5F7), pure white cards (#FFFFFF), subtle 1px
  hairline borders (#E5E5EA), charcoal typography (#1D1D1F), and Apple Blue (#0071E3).
- Custom Frame/Label buttons and segmented controls so colors render consistently
  on macOS, Windows, and Linux without native button overrides.

Demonstrates:
- Task 3: Dedicated Polymorphism Lab tab + live polymorphic pricing on menu cards.
- Task 4: Intuitive GUI covering ordering, menu management, receipts, and reports.
- Task 5 & 8: Add, View, Search, Update, and Delete objects stored in Python lists.
- Task 6: Multi-entity order checkout with business rule enforcement & safe validation.
"""

from __future__ import annotations

import platform
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Dict, List, Optional, Tuple

from models import BeverageItem, Customer, DessertItem, FoodItem, MenuItem, Order
from restaurant import Restaurant


# ---------------------------------------------------------------------------
# Apple-Inspired Design Tokens
# ---------------------------------------------------------------------------

BG_CANVAS = "#F5F5F7"
BG_CARD = "#FFFFFF"
BG_SUBTLE = "#F2F2F7"
BG_HOVER = "#F8F8FA"
BORDER_LIGHT = "#E5E5EA"
BORDER_INPUT = "#D2D2D7"

TEXT_PRIMARY = "#1D1D1F"
TEXT_SECONDARY = "#6E6E73"
TEXT_MUTED = "#86868B"

ACCENT_BLUE = "#0071E3"
ACCENT_BLUE_HOVER = "#0077ED"
ACCENT_BLUE_TINT = "#E8F2FC"

SUCCESS_BG = "#E8F8EE"
SUCCESS_FG = "#1E8E3E"
WARNING_BG = "#FFF4E5"
WARNING_FG = "#B25000"
DANGER_BG = "#FFEBEA"
DANGER_FG = "#D70015"
DANGER_HOVER = "#FCE0DE"

CATEGORY_STYLES: Dict[str, Tuple[str, str]] = {
    "Food": ("#EEF4FF", "#0055B3"),
    "Beverage": ("#EBF9FA", "#00717D"),
    "Dessert": ("#F6EEFF", "#6E2EB9"),
    "General": ("#F2F2F7", "#6E6E73"),
}

STATUS_STYLES: Dict[str, Tuple[str, str]] = {
    "Pending": (WARNING_BG, WARNING_FG),
    "Confirmed": (ACCENT_BLUE_TINT, "#0055B3"),
    "Completed": (SUCCESS_BG, SUCCESS_FG),
    "Cancelled": (DANGER_BG, DANGER_FG),
}


def get_font_family() -> str:
    """Pick the cleanest native sans-serif font for the current OS."""
    system = platform.system()
    if system == "Darwin":
        return "SF Pro Display"
    if system == "Windows":
        return "Segoe UI"
    return "DejaVu Sans"


FONT_FAMILY = get_font_family()


def font(size: int, weight: str = "normal") -> Tuple[str, int, str]:
    return (FONT_FAMILY, size, weight)


# ---------------------------------------------------------------------------
# Reusable Apple-Style UI Primitives
# ---------------------------------------------------------------------------


class AppleButton(tk.Frame):
    """Cross-platform flat Apple-style button built from Frame + Label."""

    VARIANTS = {
        "primary": (ACCENT_BLUE, "#FFFFFF", ACCENT_BLUE_HOVER, ACCENT_BLUE),
        "secondary": (BG_SUBTLE, TEXT_PRIMARY, "#E5E5EA", BORDER_LIGHT),
        "outline": (BG_CARD, ACCENT_BLUE, ACCENT_BLUE_TINT, BORDER_INPUT),
        "danger": (DANGER_BG, DANGER_FG, DANGER_HOVER, "#F7C6C2"),
        "subtle": (BG_CARD, TEXT_SECONDARY, BG_SUBTLE, BG_CARD),
    }

    def __init__(
        self,
        parent: tk.Misc,
        text: str,
        command: Optional[Callable[[], None]] = None,
        variant: str = "primary",
        padx: int = 16,
        pady: int = 8,
        text_size: int = 12,
        bold: bool = True,
        width: Optional[int] = None,
    ) -> None:
        bg, fg, hover_bg, border_color = self.VARIANTS.get(
            variant, self.VARIANTS["primary"]
        )
        super().__init__(
            parent,
            bg=bg,
            highlightthickness=1,
            highlightbackground=border_color,
            cursor="hand2",
        )
        self._bg = bg
        self._fg = fg
        self._hover_bg = hover_bg
        self._command = command
        self._enabled = True

        weight = "bold" if bold else "normal"
        self._label = tk.Label(
            self,
            text=text,
            bg=bg,
            fg=fg,
            font=font(text_size, weight),
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        if width is not None:
            self._label.configure(width=width)
        self._label.pack(fill="both", expand=True)

        for widget in (self, self._label):
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)

    def _on_click(self, _event: tk.Event) -> None:
        if self._enabled and self._command is not None:
            self._command()

    def _on_enter(self, _event: tk.Event) -> None:
        if self._enabled:
            self.configure(bg=self._hover_bg)
            self._label.configure(bg=self._hover_bg)

    def _on_leave(self, _event: tk.Event) -> None:
        if self._enabled:
            self.configure(bg=self._bg)
            self._label.configure(bg=self._bg)

    def set_text(self, text: str) -> None:
        self._label.configure(text=text)

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        if enabled:
            self.configure(bg=self._bg, cursor="hand2")
            self._label.configure(bg=self._bg, fg=self._fg, cursor="hand2")
        else:
            self.configure(bg="#E5E5EA", cursor="arrow")
            self._label.configure(bg="#E5E5EA", fg=TEXT_MUTED, cursor="arrow")


def make_pill(
    parent: tk.Misc, text: str, bg: str, fg: str, padx: int = 9, pady: int = 3
) -> tk.Label:
    """Create a compact status or category badge."""
    return tk.Label(
        parent,
        text=text,
        bg=bg,
        fg=fg,
        font=font(10, "bold"),
        padx=padx,
        pady=pady,
    )


def make_card(parent: tk.Misc, padx: int = 18, pady: int = 16) -> tk.Frame:
    """Create a crisp white card with Apple-style 1px border."""
    outer = tk.Frame(
        parent,
        bg=BG_CARD,
        highlightthickness=1,
        highlightbackground=BORDER_LIGHT,
    )
    inner = tk.Frame(outer, bg=BG_CARD, padx=padx, pady=pady)
    inner.pack(fill="both", expand=True)
    outer.body = inner  # type: ignore[attr-defined]
    return outer


# ---------------------------------------------------------------------------
# Main GUI Application
# ---------------------------------------------------------------------------


class RestaurantGUI:
    """Apple-inspired Restaurant Ordering System GUI."""

    TABS = [
        ("pos", "Order Counter"),
        ("menu", "Menu Catalog"),
        ("orders", "Orders & Receipts"),
        ("poly", "Polymorphism Lab"),
    ]

    def __init__(self, restaurant: Restaurant) -> None:
        self.restaurant = restaurant
        self.root = tk.Tk()
        self.root.title(f"{restaurant.name} — Restaurant Ordering System")
        self.root.configure(bg=BG_CANVAS)
        self.root.minsize(1080, 700)
        self._center_window(1240, 790)

        # UI State
        self.active_tab = "pos"
        self.pos_search_var = tk.StringVar()
        self.pos_category = "All"
        self.cart: Dict[str, int] = {}  # item_id -> quantity
        self.selected_customer_var = tk.StringVar()
        self.table_var = tk.StringVar(value="1")

        self.catalog_search_var = tk.StringVar()
        self.catalog_category = "All"
        self.selected_catalog_id: Optional[str] = None
        self.selected_order_id: Optional[str] = None

        self._configure_ttk_styles()
        self._build_layout()
        self._switch_tab("pos")

    def _center_window(self, width: int, height: int) -> None:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2 - 20)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Apple.Treeview",
            background=BG_CARD,
            fieldbackground=BG_CARD,
            foreground=TEXT_PRIMARY,
            rowheight=38,
            borderwidth=0,
            relief="flat",
            font=font(11, "normal"),
        )
        style.configure(
            "Apple.Treeview.Heading",
            background=BG_SUBTLE,
            foreground=TEXT_SECONDARY,
            borderwidth=0,
            relief="flat",
            font=font(11, "bold"),
            padding=(10, 8),
        )
        style.map(
            "Apple.Treeview",
            background=[("selected", ACCENT_BLUE_TINT)],
            foreground=[("selected", TEXT_PRIMARY)],
        )
        style.configure(
            "TCombobox",
            fieldbackground=BG_CARD,
            background=BG_CARD,
            foreground=TEXT_PRIMARY,
            padding=6,
        )

    # ------------------------------------------------------------------
    # Top Navigation Bar & View Container
    # ------------------------------------------------------------------

    def _build_layout(self) -> None:
        # Top Navigation Bar
        header = tk.Frame(self.root, bg=BG_CARD, height=68)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        divider = tk.Frame(self.root, bg=BORDER_LIGHT, height=1)
        divider.pack(fill="x", side="top")

        header_inner = tk.Frame(header, bg=BG_CARD, padx=26)
        header_inner.pack(fill="both", expand=True)

        # Left Brand Identity
        brand_frame = tk.Frame(header_inner, bg=BG_CARD)
        brand_frame.pack(side="left", pady=12)

        logo_badge = tk.Label(
            brand_frame,
            text="AB",
            bg=TEXT_PRIMARY,
            fg="#FFFFFF",
            font=font(12, "bold"),
            padx=9,
            pady=5,
        )
        logo_badge.pack(side="left", padx=(0, 12))

        title_stack = tk.Frame(brand_frame, bg=BG_CARD)
        title_stack.pack(side="left")
        tk.Label(
            title_stack,
            text=self.restaurant.name,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(15, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_stack,
            text="Restaurant Ordering System",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(10, "normal"),
        ).pack(anchor="w")

        # Right Summary Pill
        self.header_stats_label = make_pill(
            header_inner, "", BG_SUBTLE, TEXT_SECONDARY, padx=12, pady=6
        )
        self.header_stats_label.pack(side="right", pady=18)

        # Center Segmented Navigation Control
        seg_outer = tk.Frame(
            header_inner,
            bg=BG_SUBTLE,
            padx=4,
            pady=4,
        )
        seg_outer.pack(side="right", padx=(0, 18), pady=14)

        self.nav_buttons: Dict[str, tk.Label] = {}
        for key, label in self.TABS:
            btn = tk.Label(
                seg_outer,
                text=label,
                bg=BG_SUBTLE,
                fg=TEXT_SECONDARY,
                font=font(11, "bold"),
                padx=14,
                pady=6,
                cursor="hand2",
            )
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda _e, k=key: self._switch_tab(k))
            self.nav_buttons[key] = btn

        # Main Content Stage
        self.content_stage = tk.Frame(self.root, bg=BG_CANVAS)
        self.content_stage.pack(fill="both", expand=True)

        self.views: Dict[str, tk.Frame] = {
            "pos": self._build_pos_view(),
            "menu": self._build_menu_view(),
            "orders": self._build_orders_view(),
            "poly": self._build_poly_view(),
        }

    def _update_header_stats(self) -> None:
        item_count = len(self.restaurant.menu_items)
        order_count = len(self.restaurant.orders)
        rev = self.restaurant.total_revenue()
        self.header_stats_label.configure(
            text=f"{item_count} Menu Items  •  {order_count} Orders  •  ${rev:.2f}"
        )

    def _switch_tab(self, tab_key: str) -> None:
        self.active_tab = tab_key
        for key, btn in self.nav_buttons.items():
            if key == tab_key:
                btn.configure(bg=BG_CARD, fg=TEXT_PRIMARY)
            else:
                btn.configure(bg=BG_SUBTLE, fg=TEXT_SECONDARY)

        for key, frame in self.views.items():
            if key == tab_key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()

        self._refresh_active_view()

    def _refresh_active_view(self) -> None:
        self._update_header_stats()
        if self.active_tab == "pos":
            self._refresh_customer_dropdown()
            self._render_pos_cards()
            self._render_cart()
        elif self.active_tab == "menu":
            self._refresh_catalog_table()
        elif self.active_tab == "orders":
            self._refresh_orders_table()
        elif self.active_tab == "poly":
            self._refresh_poly_table()

    # ------------------------------------------------------------------
    # View 1: Order Counter (POS)
    # ------------------------------------------------------------------

    def _build_pos_view(self) -> tk.Frame:
        view = tk.Frame(self.content_stage, bg=BG_CANVAS, padx=26, pady=22)

        # Left Column: Menu Selection
        left_col = tk.Frame(view, bg=BG_CANVAS)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 20))

        # Title + Search Row
        top_row = tk.Frame(left_col, bg=BG_CANVAS)
        top_row.pack(fill="x", pady=(0, 14))

        title_block = tk.Frame(top_row, bg=BG_CANVAS)
        title_block.pack(side="left")
        tk.Label(
            title_block,
            text="Select Dishes & Drinks",
            bg=BG_CANVAS,
            fg=TEXT_PRIMARY,
            font=font(20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_block,
            text="Polymorphic pricing applies automatically by item type.",
            bg=BG_CANVAS,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
        ).pack(anchor="w")

        # Search input box
        search_box = tk.Frame(
            top_row,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER_INPUT,
            padx=10,
            pady=6,
        )
        search_box.pack(side="right", pady=6)
        tk.Label(
            search_box, text="Search", bg=BG_CARD, fg=TEXT_MUTED, font=font(11, "normal")
        ).pack(side="left", padx=(0, 6))
        search_entry = tk.Entry(
            search_box,
            textvariable=self.pos_search_var,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            relief="flat",
            font=font(12, "normal"),
            width=20,
        )
        search_entry.pack(side="left")
        self.pos_search_var.trace_add("write", lambda *_: self._render_pos_cards())

        # Category Filter Pills
        filter_row = tk.Frame(left_col, bg=BG_CANVAS)
        filter_row.pack(fill="x", pady=(0, 14))
        self.pos_filter_pills: Dict[str, tk.Label] = {}
        for cat in ("All", "Food", "Beverage", "Dessert"):
            pill = tk.Label(
                filter_row,
                text=cat,
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
                font=font(11, "bold"),
                padx=14,
                pady=6,
                cursor="hand2",
                highlightthickness=1,
                highlightbackground=BORDER_LIGHT,
            )
            pill.pack(side="left", padx=(0, 8))
            pill.bind("<Button-1>", lambda _e, c=cat: self._set_pos_category(c))
            self.pos_filter_pills[cat] = pill

        # Scrollable Menu Cards Canvas
        canvas_wrap = tk.Frame(left_col, bg=BG_CANVAS)
        canvas_wrap.pack(fill="both", expand=True)

        self.pos_canvas = tk.Canvas(
            canvas_wrap, bg=BG_CANVAS, highlightthickness=0, bd=0
        )
        pos_scroll = ttk.Scrollbar(
            canvas_wrap, orient="vertical", command=self.pos_canvas.yview
        )
        self.pos_cards_frame = tk.Frame(self.pos_canvas, bg=BG_CANVAS)

        self.pos_cards_frame.bind(
            "<Configure>",
            lambda _e: self.pos_canvas.configure(
                scrollregion=self.pos_canvas.bbox("all")
            ),
        )
        self.pos_canvas_window = self.pos_canvas.create_window(
            (0, 0), window=self.pos_cards_frame, anchor="nw"
        )
        self.pos_canvas.bind(
            "<Configure>",
            lambda e: self.pos_canvas.itemconfigure(
                self.pos_canvas_window, width=e.width
            ),
        )
        self.pos_canvas.configure(yscrollcommand=pos_scroll.set)
        self.pos_canvas.pack(side="left", fill="both", expand=True)
        pos_scroll.pack(side="right", fill="y")

        # Mouse wheel support on canvas
        self.pos_canvas.bind(
            "<Enter>",
            lambda _e: self.pos_canvas.bind_all("<MouseWheel>", self._on_pos_wheel),
        )
        self.pos_canvas.bind(
            "<Leave>", lambda _e: self.pos_canvas.unbind_all("<MouseWheel>")
        )

        # Right Column: Your Order Summary Card
        right_col = make_card(view, padx=20, pady=18)
        right_col.configure(width=390)
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)
        order_panel = right_col.body  # type: ignore[attr-defined]

        tk.Label(
            order_panel,
            text="Your Order",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(18, "bold"),
        ).pack(anchor="w")
        tk.Label(
            order_panel,
            text="Assign a guest, table, and review totals.",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
        ).pack(anchor="w", pady=(0, 14))

        # Customer Selector + New Customer Button
        tk.Label(
            order_panel, text="Guest", bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "bold")
        ).pack(anchor="w")
        cust_row = tk.Frame(order_panel, bg=BG_CARD)
        cust_row.pack(fill="x", pady=(4, 10))

        self.customer_combo = ttk.Combobox(
            cust_row,
            textvariable=self.selected_customer_var,
            state="readonly",
            font=font(11, "normal"),
        )
        self.customer_combo.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.customer_combo.bind("<<ComboboxSelected>>", lambda _e: self._render_cart())

        AppleButton(
            cust_row,
            text="+ Guest",
            command=self._open_new_customer_modal,
            variant="secondary",
            padx=10,
            pady=5,
            text_size=11,
        ).pack(side="right")

        # Table Number Row
        table_row = tk.Frame(order_panel, bg=BG_CARD)
        table_row.pack(fill="x", pady=(0, 12))
        tk.Label(
            table_row,
            text="Table Number (0 = Takeaway)",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "bold"),
        ).pack(side="left")
        table_entry = tk.Entry(
            table_row,
            textvariable=self.table_var,
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            relief="flat",
            justify="center",
            font=font(12, "bold"),
            width=6,
        )
        table_entry.pack(side="right", ipady=4)

        tk.Frame(order_panel, bg=BORDER_LIGHT, height=1).pack(fill="x", pady=(0, 10))

        # Cart Items List (Scrollable)
        cart_wrap = tk.Frame(order_panel, bg=BG_CARD)
        cart_wrap.pack(fill="both", expand=True)

        self.cart_canvas = tk.Canvas(cart_wrap, bg=BG_CARD, highlightthickness=0, bd=0)
        cart_scroll = ttk.Scrollbar(
            cart_wrap, orient="vertical", command=self.cart_canvas.yview
        )
        self.cart_items_frame = tk.Frame(self.cart_canvas, bg=BG_CARD)
        self.cart_items_frame.bind(
            "<Configure>",
            lambda _e: self.cart_canvas.configure(
                scrollregion=self.cart_canvas.bbox("all")
            ),
        )
        self.cart_window = self.cart_canvas.create_window(
            (0, 0), window=self.cart_items_frame, anchor="nw"
        )
        self.cart_canvas.bind(
            "<Configure>",
            lambda e: self.cart_canvas.itemconfigure(self.cart_window, width=e.width),
        )
        self.cart_canvas.configure(yscrollcommand=cart_scroll.set)
        self.cart_canvas.pack(side="left", fill="both", expand=True)
        cart_scroll.pack(side="right", fill="y")

        # Totals Footer
        tk.Frame(order_panel, bg=BORDER_LIGHT, height=1).pack(fill="x", pady=(10, 12))

        self.subtotal_label = self._make_summary_row(order_panel, "Subtotal", "$0.00")
        self.discount_label = self._make_summary_row(
            order_panel, "VIP Loyalty (10%)", "$0.00", fg=SUCCESS_FG
        )

        total_row = tk.Frame(order_panel, bg=BG_CARD)
        total_row.pack(fill="x", pady=(6, 12))
        tk.Label(
            total_row, text="Total", bg=BG_CARD, fg=TEXT_PRIMARY, font=font(15, "bold")
        ).pack(side="left")
        self.total_label = tk.Label(
            total_row, text="$0.00", bg=BG_CARD, fg=TEXT_PRIMARY, font=font(18, "bold")
        )
        self.total_label.pack(side="right")

        # Inline Alert Message
        self.pos_feedback = tk.Label(
            order_panel,
            text="",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(10, "normal"),
            wraplength=340,
            justify="left",
        )
        self.pos_feedback.pack(fill="x", pady=(0, 8))

        # Action Buttons
        btn_row = tk.Frame(order_panel, bg=BG_CARD)
        btn_row.pack(fill="x")
        AppleButton(
            btn_row,
            text="Clear",
            command=self._clear_cart,
            variant="secondary",
            padx=14,
            pady=10,
            text_size=12,
        ).pack(side="left", padx=(0, 10))

        self.checkout_btn = AppleButton(
            btn_row,
            text="Place & Confirm Order",
            command=self._checkout_order,
            variant="primary",
            padx=16,
            pady=10,
            text_size=12,
        )
        self.checkout_btn.pack(side="right", fill="x", expand=True)

        return view

    def _make_summary_row(
        self, parent: tk.Misc, title: str, initial: str, fg: str = TEXT_PRIMARY
    ) -> tk.Label:
        row = tk.Frame(parent, bg=BG_CARD)
        row.pack(fill="x", pady=2)
        tk.Label(
            row, text=title, bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "normal")
        ).pack(side="left")
        val = tk.Label(row, text=initial, bg=BG_CARD, fg=fg, font=font(11, "bold"))
        val.pack(side="right")
        return val

    def _on_pos_wheel(self, event: tk.Event) -> None:
        if platform.system() == "Darwin":
            self.pos_canvas.yview_scroll(int(-1 * event.delta), "units")
        else:
            self.pos_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _set_pos_category(self, category: str) -> None:
        self.pos_category = category
        self._render_pos_cards()

    def _render_pos_cards(self) -> None:
        for cat, pill in self.pos_filter_pills.items():
            if cat == self.pos_category:
                pill.configure(
                    bg=TEXT_PRIMARY, fg="#FFFFFF", highlightbackground=TEXT_PRIMARY
                )
            else:
                pill.configure(
                    bg=BG_CARD, fg=TEXT_SECONDARY, highlightbackground=BORDER_LIGHT
                )

        for widget in self.pos_cards_frame.winfo_children():
            widget.destroy()

        items = self.restaurant.search_menu_items(
            self.pos_search_var.get(), self.pos_category
        )

        if not items:
            empty = make_card(self.pos_cards_frame, padx=24, pady=36)
            empty.pack(fill="x", pady=8)
            tk.Label(
                empty.body,  # type: ignore[attr-defined]
                text="No menu items match your search.",
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
                font=font(13, "bold"),
            ).pack()
            return

        self.pos_cards_frame.columnconfigure(0, weight=1, uniform="card")
        self.pos_cards_frame.columnconfigure(1, weight=1, uniform="card")

        for idx, item in enumerate(items):
            row_idx = idx // 2
            col_idx = idx % 2
            pad_r = 10 if col_idx == 0 else 0
            pad_l = 0 if col_idx == 0 else 4

            card = make_card(self.pos_cards_frame, padx=16, pady=14)
            card.grid(
                row=row_idx,
                column=col_idx,
                sticky="nsew",
                padx=(pad_l, pad_r),
                pady=(0, 12),
            )
            body = card.body  # type: ignore[attr-defined]

            # Card Header: Category Pill + Stock Pill
            top = tk.Frame(body, bg=BG_CARD)
            top.pack(fill="x", pady=(0, 8))

            cat_bg, cat_fg = CATEGORY_STYLES.get(
                item.category, CATEGORY_STYLES["General"]
            )
            make_pill(top, f"{item.category} • {item.item_id}", cat_bg, cat_fg).pack(
                side="left"
            )

            if not item.available or item.stock == 0:
                s_bg, s_fg, s_txt = DANGER_BG, DANGER_FG, "Out of Stock"
            elif item.stock <= 4:
                s_bg, s_fg, s_txt = WARNING_BG, WARNING_FG, f"Only {item.stock} left"
            else:
                s_bg, s_fg, s_txt = SUCCESS_BG, SUCCESS_FG, f"{item.stock} in stock"
            make_pill(top, s_txt, s_bg, s_fg).pack(side="right")

            # Item Name & Polymorphic Description
            tk.Label(
                body,
                text=item.name,
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(14, "bold"),
                anchor="w",
                wraplength=290,
                justify="left",
            ).pack(fill="x")

            tk.Label(
                body,
                text=item.describe(),
                bg=BG_CARD,
                fg=TEXT_SECONDARY,
                font=font(11, "normal"),
                anchor="w",
                wraplength=290,
                justify="left",
            ).pack(fill="x", pady=(3, 12))

            # Price + Add Button Footer
            footer = tk.Frame(body, bg=BG_CARD)
            footer.pack(fill="x", side="bottom")

            price_stack = tk.Frame(footer, bg=BG_CARD)
            price_stack.pack(side="left")
            tk.Label(
                price_stack,
                text=f"${item.calculate_price():.2f}",
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(16, "bold"),
            ).pack(anchor="w")
            tk.Label(
                price_stack,
                text=f"Base ${item.base_price:.2f} ({item.get_pricing_note()})",
                bg=BG_CARD,
                fg=TEXT_MUTED,
                font=font(10, "normal"),
            ).pack(anchor="w")

            in_cart = self.cart.get(item.item_id, 0)
            btn_label = f"+ Add ({in_cart})" if in_cart > 0 else "+ Add"
            add_btn = AppleButton(
                footer,
                text=btn_label,
                command=lambda iid=item.item_id: self._add_to_cart(iid),
                variant="primary" if item.is_orderable(1) else "secondary",
                padx=14,
                pady=7,
                text_size=11,
            )
            if not item.is_orderable(1):
                add_btn.set_enabled(False)
                add_btn.set_text("Unavailable")
            add_btn.pack(side="right", pady=4)

    def _refresh_customer_dropdown(self) -> None:
        customers = self.restaurant.customers
        labels = [
            f"{c.customer_id} — {c.name} ({c.loyalty_points} pts)" for c in customers
        ]
        self.customer_combo["values"] = labels
        if labels and (
            not self.selected_customer_var.get()
            or self.selected_customer_var.get() not in labels
        ):
            self.selected_customer_var.set(labels[0])

    def _selected_customer(self) -> Optional[Customer]:
        val = self.selected_customer_var.get().strip()
        if not val:
            return None
        cid = val.split("—")[0].strip()
        return self.restaurant.find_customer_by_id(cid)

    def _set_pos_feedback(self, msg: str, is_error: bool = False) -> None:
        if not msg:
            self.pos_feedback.configure(text="", bg=BG_CARD)
            return
        if is_error:
            self.pos_feedback.configure(
                text=msg, bg=DANGER_BG, fg=DANGER_FG, padx=10, pady=8
            )
        else:
            self.pos_feedback.configure(
                text=msg, bg=SUCCESS_BG, fg=SUCCESS_FG, padx=10, pady=8
            )

    def _add_to_cart(self, item_id: str) -> None:
        item = self.restaurant.find_menu_item_by_id(item_id)
        if item is None:
            return
        current_qty = self.cart.get(item_id, 0)
        if not item.available:
            self._set_pos_feedback(f"'{item.name}' is currently unavailable.", True)
            return
        if current_qty + 1 > item.stock:
            self._set_pos_feedback(
                f"Stock limit reached for '{item.name}' ({item.stock} available).", True
            )
            return

        self.cart[item_id] = current_qty + 1
        self._set_pos_feedback("")
        self._render_pos_cards()
        self._render_cart()

    def _change_cart_qty(self, item_id: str, delta: int) -> None:
        item = self.restaurant.find_menu_item_by_id(item_id)
        if item is None:
            self.cart.pop(item_id, None)
            self._render_cart()
            return

        new_qty = self.cart.get(item_id, 0) + delta
        if new_qty <= 0:
            self.cart.pop(item_id, None)
        elif new_qty > item.stock:
            self._set_pos_feedback(
                f"Only {item.stock} of '{item.name}' available in stock.", True
            )
            return
        else:
            self.cart[item_id] = new_qty
            self._set_pos_feedback("")

        self._render_pos_cards()
        self._render_cart()

    def _clear_cart(self) -> None:
        self.cart.clear()
        self._set_pos_feedback("")
        self._render_pos_cards()
        self._render_cart()

    def _render_cart(self) -> None:
        for widget in self.cart_items_frame.winfo_children():
            widget.destroy()

        if not self.cart:
            tk.Label(
                self.cart_items_frame,
                text="Your order bag is empty.\nTap '+ Add' on any menu item to begin.",
                bg=BG_CARD,
                fg=TEXT_MUTED,
                font=font(11, "normal"),
                justify="center",
                pady=36,
            ).pack(fill="x")
        else:
            for item_id, qty in list(self.cart.items()):
                item = self.restaurant.find_menu_item_by_id(item_id)
                if item is None:
                    continue
                line_total = round(item.calculate_price() * qty, 2)

                row = tk.Frame(self.cart_items_frame, bg=BG_CARD, pady=6)
                row.pack(fill="x")

                info = tk.Frame(row, bg=BG_CARD)
                info.pack(side="left", fill="x", expand=True)
                tk.Label(
                    info,
                    text=item.name,
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    font=font(11, "bold"),
                    anchor="w",
                ).pack(fill="x")
                tk.Label(
                    info,
                    text=f"${item.calculate_price():.2f} each",
                    bg=BG_CARD,
                    fg=TEXT_MUTED,
                    font=font(10, "normal"),
                    anchor="w",
                ).pack(fill="x")

                ctrl = tk.Frame(row, bg=BG_CARD)
                ctrl.pack(side="right")

                AppleButton(
                    ctrl,
                    text="−",
                    command=lambda iid=item_id: self._change_cart_qty(iid, -1),
                    variant="secondary",
                    padx=7,
                    pady=2,
                    text_size=11,
                ).pack(side="left")
                tk.Label(
                    ctrl,
                    text=str(qty),
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    font=font(11, "bold"),
                    width=3,
                ).pack(side="left")
                AppleButton(
                    ctrl,
                    text="+",
                    command=lambda iid=item_id: self._change_cart_qty(iid, 1),
                    variant="secondary",
                    padx=7,
                    pady=2,
                    text_size=11,
                ).pack(side="left", padx=(0, 8))

                tk.Label(
                    ctrl,
                    text=f"${line_total:.2f}",
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    font=font(11, "bold"),
                    width=7,
                    anchor="e",
                ).pack(side="left")

        # Update subtotal, VIP discount, and total
        subtotal = 0.0
        for item_id, qty in self.cart.items():
            item = self.restaurant.find_menu_item_by_id(item_id)
            if item is not None:
                subtotal += item.calculate_price() * qty
        subtotal = round(subtotal, 2)

        customer = self._selected_customer()
        discount = 0.0
        if customer is not None and customer.qualifies_for_vip_discount():
            discount = round(subtotal * Customer.VIP_DISCOUNT_RATE, 2)

        total = round(max(0.0, subtotal - discount), 2)
        self.subtotal_label.configure(text=f"${subtotal:.2f}")
        self.discount_label.configure(
            text=f"-${discount:.2f}" if discount > 0 else "$0.00"
        )
        self.total_label.configure(text=f"${total:.2f}")

    def _checkout_order(self) -> None:
        customer = self._selected_customer()
        if customer is None:
            self._set_pos_feedback("Please select or create a guest first.", True)
            return

        try:
            table_num = int(self.table_var.get().strip())
        except ValueError:
            self._set_pos_feedback(
                "Table number must be a whole number (0 for Takeaway).", True
            )
            return

        cart_pairs = list(self.cart.items())
        try:
            order = self.restaurant.place_and_confirm_order(
                customer_id=customer.customer_id,
                table_number=table_num,
                item_quantities=cart_pairs,
            )
        except (ValueError, TypeError) as err:
            self._set_pos_feedback(str(err), True)
            return

        self.cart.clear()
        self._set_pos_feedback(
            f"Order {order.order_id} confirmed! +{order.points_earned} loyalty pts earned.",
            False,
        )
        self._refresh_active_view()
        self._show_receipt_modal(order)

    def _open_new_customer_modal(self) -> None:
        modal = tk.Toplevel(self.root)
        modal.title("Register New Guest")
        modal.configure(bg=BG_CARD)
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        frame = tk.Frame(modal, bg=BG_CARD, padx=24, pady=20)
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="New Guest Profile",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(16, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        name_var = tk.StringVar()
        phone_var = tk.StringVar()

        tk.Label(
            frame, text="Full Name", bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "bold")
        ).pack(anchor="w")
        tk.Entry(
            frame,
            textvariable=name_var,
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            relief="flat",
            font=font(12, "normal"),
            width=30,
        ).pack(fill="x", ipady=6, pady=(4, 10))

        tk.Label(
            frame,
            text="Phone Number",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "bold"),
        ).pack(anchor="w")
        tk.Entry(
            frame,
            textvariable=phone_var,
            bg=BG_SUBTLE,
            fg=TEXT_PRIMARY,
            relief="flat",
            font=font(12, "normal"),
            width=30,
        ).pack(fill="x", ipady=6, pady=(4, 12))

        err_label = tk.Label(
            frame, text="", bg=BG_CARD, fg=DANGER_FG, font=font(10, "normal")
        )
        err_label.pack(anchor="w", pady=(0, 8))

        def save_customer() -> None:
            try:
                cid = self.restaurant.generate_customer_id()
                customer = Customer(cid, name_var.get(), phone_var.get())
                self.restaurant.add_customer(customer)
                self._refresh_customer_dropdown()
                self.selected_customer_var.set(
                    f"{customer.customer_id} — {customer.name} ({customer.loyalty_points} pts)"
                )
                self._render_cart()
                modal.destroy()
            except ValueError as err:
                err_label.configure(text=str(err))

        btns = tk.Frame(frame, bg=BG_CARD)
        btns.pack(fill="x", pady=(6, 0))
        AppleButton(
            btns, text="Cancel", command=modal.destroy, variant="secondary"
        ).pack(side="left")
        AppleButton(
            btns, text="Save Guest", command=save_customer, variant="primary"
        ).pack(side="right")

    def _show_receipt_modal(self, order: Order) -> None:
        modal = tk.Toplevel(self.root)
        modal.title(f"Receipt — {order.order_id}")
        modal.configure(bg=BG_CARD)
        modal.resizable(False, False)
        modal.transient(self.root)

        wrap = tk.Frame(modal, bg=BG_CARD, padx=26, pady=22)
        wrap.pack(fill="both", expand=True)

        make_pill(wrap, "ORDER CONFIRMED", SUCCESS_BG, SUCCESS_FG).pack(anchor="w")
        tk.Label(
            wrap,
            text=f"{self.restaurant.name} Receipt",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(17, "bold"),
        ).pack(anchor="w", pady=(8, 2))
        tk.Label(
            wrap,
            text=f"{order.order_id}  •  {order.customer.name}  •  {order.table_label()}",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
        ).pack(anchor="w", pady=(0, 12))

        tk.Frame(wrap, bg=BORDER_LIGHT, height=1).pack(fill="x", pady=6)

        for line in order.items:
            row = tk.Frame(wrap, bg=BG_CARD)
            row.pack(fill="x", pady=3)
            tk.Label(
                row,
                text=f"{line.menu_item.name} × {line.quantity}",
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(11, "normal"),
            ).pack(side="left")
            tk.Label(
                row,
                text=f"${line.get_subtotal():.2f}",
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(11, "bold"),
            ).pack(side="right", padx=(24, 0))

        tk.Frame(wrap, bg=BORDER_LIGHT, height=1).pack(fill="x", pady=8)

        if order.discount_applied > 0:
            drow = tk.Frame(wrap, bg=BG_CARD)
            drow.pack(fill="x", pady=2)
            tk.Label(
                drow,
                text="VIP Loyalty Discount (10%)",
                bg=BG_CARD,
                fg=SUCCESS_FG,
                font=font(11, "normal"),
            ).pack(side="left")
            tk.Label(
                drow,
                text=f"-${order.discount_applied:.2f}",
                bg=BG_CARD,
                fg=SUCCESS_FG,
                font=font(11, "bold"),
            ).pack(side="right")

        trow = tk.Frame(wrap, bg=BG_CARD)
        trow.pack(fill="x", pady=(6, 14))
        tk.Label(
            trow, text="Total Paid", bg=BG_CARD, fg=TEXT_PRIMARY, font=font(14, "bold")
        ).pack(side="left")
        tk.Label(
            trow,
            text=f"${order.calculate_total():.2f}",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(16, "bold"),
        ).pack(side="right")

        AppleButton(
            wrap, text="Done", command=modal.destroy, variant="primary"
        ).pack(fill="x")

    # ------------------------------------------------------------------
    # View 2: Menu Catalog (Full CRUD & Search)
    # ------------------------------------------------------------------

    def _build_menu_view(self) -> tk.Frame:
        view = tk.Frame(self.content_stage, bg=BG_CANVAS, padx=26, pady=22)

        # Toolbar
        toolbar = tk.Frame(view, bg=BG_CANVAS)
        toolbar.pack(fill="x", pady=(0, 14))

        left_t = tk.Frame(toolbar, bg=BG_CANVAS)
        left_t.pack(side="left")
        tk.Label(
            left_t,
            text="Menu Catalog",
            bg=BG_CANVAS,
            fg=TEXT_PRIMARY,
            font=font(20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            left_t,
            text="Add, search, update, or remove MenuItem objects stored in the restaurant list.",
            bg=BG_CANVAS,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
        ).pack(anchor="w")

        right_t = tk.Frame(toolbar, bg=BG_CANVAS)
        right_t.pack(side="right", pady=4)

        search_box = tk.Frame(
            right_t,
            bg=BG_CARD,
            highlightthickness=1,
            highlightbackground=BORDER_INPUT,
            padx=10,
            pady=6,
        )
        search_box.pack(side="left", padx=(0, 10))
        tk.Label(
            search_box, text="Search", bg=BG_CARD, fg=TEXT_MUTED, font=font(11, "normal")
        ).pack(side="left", padx=(0, 6))
        tk.Entry(
            search_box,
            textvariable=self.catalog_search_var,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            relief="flat",
            font=font(12, "normal"),
            width=18,
        ).pack(side="left")
        self.catalog_search_var.trace_add(
            "write", lambda *_: self._refresh_catalog_table()
        )

        AppleButton(
            right_t,
            text="+ Add Menu Item",
            command=self._open_add_item_modal,
            variant="primary",
            padx=16,
            pady=8,
            text_size=12,
        ).pack(side="left")

        # Main Split: Table on Left, Inspector/Editor on Right
        body = tk.Frame(view, bg=BG_CANVAS)
        body.pack(fill="both", expand=True)

        table_card = make_card(body, padx=0, pady=0)
        table_card.pack(side="left", fill="both", expand=True, padx=(0, 18))

        cols = ("id", "name", "type", "base", "final", "stock", "status")
        self.catalog_tree = ttk.Treeview(
            table_card.body,  # type: ignore[attr-defined]
            columns=cols,
            show="headings",
            style="Apple.Treeview",
            selectmode="browse",
        )
        headings = [
            ("id", "ID", 70),
            ("name", "Item Name", 220),
            ("type", "Subclass", 110),
            ("base", "Base Price", 95),
            ("final", "Final Price", 95),
            ("stock", "Stock", 70),
            ("status", "Status", 100),
        ]
        for col_id, title, w in headings:
            self.catalog_tree.heading(col_id, text=title)
            self.catalog_tree.column(
                col_id,
                width=w,
                anchor="center" if col_id in ("id", "stock", "status") else "w",
            )

        tree_scroll = ttk.Scrollbar(
            table_card.body, orient="vertical", command=self.catalog_tree.yview  # type: ignore[attr-defined]
        )
        self.catalog_tree.configure(yscrollcommand=tree_scroll.set)
        self.catalog_tree.pack(side="left", fill="both", expand=True)
        tree_scroll.pack(side="right", fill="y")
        self.catalog_tree.bind("<<TreeviewSelect>>", self._on_catalog_select)

        # Right Editor Card
        editor_card = make_card(body, padx=20, pady=18)
        editor_card.configure(width=330)
        editor_card.pack(side="right", fill="y")
        editor_card.pack_propagate(False)
        ed = editor_card.body  # type: ignore[attr-defined]

        tk.Label(
            ed,
            text="Item Inspector",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(16, "bold"),
        ).pack(anchor="w")
        self.ed_subtitle = tk.Label(
            ed,
            text="Select an item from the table to edit or delete.",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(10, "normal"),
            wraplength=280,
            justify="left",
        )
        self.ed_subtitle.pack(anchor="w", pady=(2, 14))

        self.ed_name_var = tk.StringVar()
        self.ed_price_var = tk.StringVar()
        self.ed_stock_var = tk.StringVar()
        self.ed_avail_var = tk.BooleanVar(value=True)

        for label_txt, var in (
            ("Item Name", self.ed_name_var),
            ("Base Price ($)", self.ed_price_var),
            ("Stock Quantity", self.ed_stock_var),
        ):
            tk.Label(
                ed, text=label_txt, bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "bold")
            ).pack(anchor="w")
            tk.Entry(
                ed,
                textvariable=var,
                bg=BG_SUBTLE,
                fg=TEXT_PRIMARY,
                relief="flat",
                font=font(12, "normal"),
            ).pack(fill="x", ipady=6, pady=(4, 10))

        tk.Checkbutton(
            ed,
            text="Available for ordering",
            variable=self.ed_avail_var,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            selectcolor=BG_CARD,
            activebackground=BG_CARD,
            font=font(11, "normal"),
        ).pack(anchor="w", pady=(2, 12))

        self.ed_feedback = tk.Label(
            ed,
            text="",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(10, "normal"),
            wraplength=280,
            justify="left",
        )
        self.ed_feedback.pack(fill="x", pady=(0, 10))

        AppleButton(
            ed,
            text="Save Changes",
            command=self._save_catalog_edit,
            variant="primary",
        ).pack(fill="x", pady=(0, 8))

        AppleButton(
            ed,
            text="Delete Selected Item",
            command=self._delete_selected_item,
            variant="danger",
        ).pack(fill="x")

        return view

    def _refresh_catalog_table(self) -> None:
        for row_id in self.catalog_tree.get_children():
            self.catalog_tree.delete(row_id)

        items = self.restaurant.search_menu_items(self.catalog_search_var.get())
        for item in items:
            status = "Available" if item.available and item.stock > 0 else "Unavailable"
            self.catalog_tree.insert(
                "",
                "end",
                iid=item.item_id,
                values=(
                    item.item_id,
                    item.name,
                    type(item).__name__,
                    f"${item.base_price:.2f}",
                    f"${item.calculate_price():.2f}",
                    item.stock,
                    status,
                ),
            )

    def _on_catalog_select(self, _event: tk.Event) -> None:
        selection = self.catalog_tree.selection()
        if not selection:
            return
        item_id = selection[0]
        item = self.restaurant.find_menu_item_by_id(item_id)
        if item is None:
            return

        self.selected_catalog_id = item.item_id
        self.ed_subtitle.configure(
            text=f"{item.item_id} • {type(item).__name__}\n{item.describe()}"
        )
        self.ed_name_var.set(item.name)
        self.ed_price_var.set(f"{item.base_price:.2f}")
        self.ed_stock_var.set(str(item.stock))
        self.ed_avail_var.set(item.available)
        self.ed_feedback.configure(text="", bg=BG_CARD)

    def _save_catalog_edit(self) -> None:
        if not self.selected_catalog_id:
            self.ed_feedback.configure(
                text="Please select an item from the table first.",
                bg=WARNING_BG,
                fg=WARNING_FG,
                padx=8,
                pady=6,
            )
            return

        try:
            price = float(self.ed_price_var.get().strip())
            stock = int(self.ed_stock_var.get().strip())
            updated = self.restaurant.update_menu_item(
                self.selected_catalog_id,
                name=self.ed_name_var.get(),
                base_price=price,
                stock=stock,
                available=self.ed_avail_var.get(),
            )
        except ValueError as err:
            self.ed_feedback.configure(
                text=str(err), bg=DANGER_BG, fg=DANGER_FG, padx=8, pady=6
            )
            return

        self.ed_feedback.configure(
            text=f"Updated {updated.item_id} successfully.",
            bg=SUCCESS_BG,
            fg=SUCCESS_FG,
            padx=8,
            pady=6,
        )
        self._refresh_active_view()
        if self.catalog_tree.exists(updated.item_id):
            self.catalog_tree.selection_set(updated.item_id)

    def _delete_selected_item(self) -> None:
        if not self.selected_catalog_id:
            self.ed_feedback.configure(
                text="Please select an item to delete.",
                bg=WARNING_BG,
                fg=WARNING_FG,
                padx=8,
                pady=6,
            )
            return

        item = self.restaurant.find_menu_item_by_id(self.selected_catalog_id)
        if item is None:
            return
        if not messagebox.askyesno(
            "Delete Menu Item",
            f"Remove '{item.name}' ({item.item_id}) from the menu?",
        ):
            return

        self.restaurant.delete_menu_item(item.item_id)
        self.cart.pop(item.item_id, None)
        self.selected_catalog_id = None
        self.ed_name_var.set("")
        self.ed_price_var.set("")
        self.ed_stock_var.set("")
        self.ed_subtitle.configure(text="Item deleted. Select another item.")
        self.ed_feedback.configure(
            text=f"Deleted '{item.name}'.",
            bg=SUCCESS_BG,
            fg=SUCCESS_FG,
            padx=8,
            pady=6,
        )
        self._refresh_active_view()

    def _open_add_item_modal(self) -> None:
        modal = tk.Toplevel(self.root)
        modal.title("Add New Menu Item")
        modal.configure(bg=BG_CARD)
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        wrap = tk.Frame(modal, bg=BG_CARD, padx=24, pady=20)
        wrap.pack(fill="both", expand=True)

        tk.Label(
            wrap,
            text="Add Menu Item",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(16, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        type_var = tk.StringVar(value="FoodItem")
        id_var = tk.StringVar()
        name_var = tk.StringVar()
        price_var = tk.StringVar()
        stock_var = tk.StringVar(value="10")

        # Subclass-specific vars
        prep_var = tk.StringVar(value="15")
        spice_var = tk.StringVar(value="Mild")
        veg_var = tk.BooleanVar(value=False)

        size_var = tk.StringVar(value="Medium")
        iced_var = tk.BooleanVar(value=True)

        cal_var = tk.StringVar(value="320")
        gf_var = tk.BooleanVar(value=False)

        tk.Label(
            wrap, text="Item Class (Subclass)", bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "bold")
        ).pack(anchor="w")
        type_combo = ttk.Combobox(
            wrap,
            textvariable=type_var,
            values=["FoodItem", "BeverageItem", "DessertItem"],
            state="readonly",
            font=font(11, "normal"),
        )
        type_combo.pack(fill="x", pady=(4, 10))

        for label_txt, var in (
            ("Item ID (e.g. F104, B204, D303)", id_var),
            ("Item Name", name_var),
            ("Base Price ($)", price_var),
            ("Initial Stock", stock_var),
        ):
            tk.Label(
                wrap, text=label_txt, bg=BG_CARD, fg=TEXT_SECONDARY, font=font(11, "bold")
            ).pack(anchor="w")
            tk.Entry(
                wrap,
                textvariable=var,
                bg=BG_SUBTLE,
                fg=TEXT_PRIMARY,
                relief="flat",
                font=font(12, "normal"),
                width=34,
            ).pack(fill="x", ipady=5, pady=(3, 8))

        extra_frame = tk.Frame(wrap, bg=BG_CARD)
        extra_frame.pack(fill="x", pady=(4, 8))

        def render_extra_fields(*_args: object) -> None:
            for w in extra_frame.winfo_children():
                w.destroy()
            chosen = type_var.get()
            if chosen == "FoodItem":
                tk.Label(
                    extra_frame,
                    text="Prep Time (mins) & Spice Level",
                    bg=BG_CARD,
                    fg=TEXT_SECONDARY,
                    font=font(11, "bold"),
                ).pack(anchor="w")
                row = tk.Frame(extra_frame, bg=BG_CARD)
                row.pack(fill="x", pady=(4, 6))
                tk.Entry(
                    row,
                    textvariable=prep_var,
                    bg=BG_SUBTLE,
                    fg=TEXT_PRIMARY,
                    relief="flat",
                    width=10,
                ).pack(side="left", ipady=5, padx=(0, 8))
                ttk.Combobox(
                    row,
                    textvariable=spice_var,
                    values=["Mild", "Medium", "Hot"],
                    state="readonly",
                    width=14,
                ).pack(side="left")
                tk.Checkbutton(
                    extra_frame,
                    text="Vegetarian dish",
                    variable=veg_var,
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    selectcolor=BG_CARD,
                ).pack(anchor="w")
            elif chosen == "BeverageItem":
                tk.Label(
                    extra_frame,
                    text="Serving Size",
                    bg=BG_CARD,
                    fg=TEXT_SECONDARY,
                    font=font(11, "bold"),
                ).pack(anchor="w")
                ttk.Combobox(
                    extra_frame,
                    textvariable=size_var,
                    values=["Small", "Medium", "Large"],
                    state="readonly",
                ).pack(fill="x", pady=(4, 6))
                tk.Checkbutton(
                    extra_frame,
                    text="Served Iced",
                    variable=iced_var,
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    selectcolor=BG_CARD,
                ).pack(anchor="w")
            else:
                tk.Label(
                    extra_frame,
                    text="Calories (kcal)",
                    bg=BG_CARD,
                    fg=TEXT_SECONDARY,
                    font=font(11, "bold"),
                ).pack(anchor="w")
                tk.Entry(
                    extra_frame,
                    textvariable=cal_var,
                    bg=BG_SUBTLE,
                    fg=TEXT_PRIMARY,
                    relief="flat",
                ).pack(fill="x", ipady=5, pady=(4, 6))
                tk.Checkbutton(
                    extra_frame,
                    text="Gluten-Free",
                    variable=gf_var,
                    bg=BG_CARD,
                    fg=TEXT_PRIMARY,
                    selectcolor=BG_CARD,
                ).pack(anchor="w")

        type_combo.bind("<<ComboboxSelected>>", render_extra_fields)
        render_extra_fields()

        err_label = tk.Label(
            wrap,
            text="",
            bg=BG_CARD,
            fg=DANGER_FG,
            font=font(10, "normal"),
            wraplength=300,
            justify="left",
        )
        err_label.pack(anchor="w", pady=(2, 8))

        def create_item() -> None:
            try:
                price = float(price_var.get().strip())
                stock = int(stock_var.get().strip())
                chosen = type_var.get()
                if chosen == "FoodItem":
                    new_obj: MenuItem = FoodItem(
                        id_var.get(),
                        name_var.get(),
                        price,
                        stock,
                        int(prep_var.get().strip()),
                        veg_var.get(),
                        spice_var.get(),
                    )
                elif chosen == "BeverageItem":
                    new_obj = BeverageItem(
                        id_var.get(),
                        name_var.get(),
                        price,
                        stock,
                        size_var.get(),
                        iced_var.get(),
                    )
                else:
                    new_obj = DessertItem(
                        id_var.get(),
                        name_var.get(),
                        price,
                        stock,
                        int(cal_var.get().strip()),
                        gf_var.get(),
                    )
                self.restaurant.add_menu_item(new_obj)
            except (ValueError, TypeError) as err:
                err_label.configure(text=str(err))
                return

            self._refresh_active_view()
            modal.destroy()

        btns = tk.Frame(wrap, bg=BG_CARD)
        btns.pack(fill="x", pady=(6, 0))
        AppleButton(
            btns, text="Cancel", command=modal.destroy, variant="secondary"
        ).pack(side="left")
        AppleButton(
            btns, text="Create Item", command=create_item, variant="primary"
        ).pack(side="right")

    # ------------------------------------------------------------------
    # View 3: Orders & Receipts
    # ------------------------------------------------------------------

    def _build_orders_view(self) -> tk.Frame:
        view = tk.Frame(self.content_stage, bg=BG_CANVAS, padx=26, pady=22)

        tk.Label(
            view,
            text="Orders & Receipts",
            bg=BG_CANVAS,
            fg=TEXT_PRIMARY,
            font=font(20, "bold"),
        ).pack(anchor="w")
        tk.Label(
            view,
            text="Review transactions, inspect itemized receipts, complete service, or test cancellation rules.",
            bg=BG_CANVAS,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
        ).pack(anchor="w", pady=(0, 14))

        body = tk.Frame(view, bg=BG_CANVAS)
        body.pack(fill="both", expand=True)

        table_card = make_card(body, padx=0, pady=0)
        table_card.pack(side="left", fill="both", expand=True, padx=(0, 18))

        cols = ("order_id", "customer", "table", "lines", "total", "status")
        self.orders_tree = ttk.Treeview(
            table_card.body,  # type: ignore[attr-defined]
            columns=cols,
            show="headings",
            style="Apple.Treeview",
            selectmode="browse",
        )
        for cid, heading, w in (
            ("order_id", "Order ID", 105),
            ("customer", "Guest", 180),
            ("table", "Service", 100),
            ("lines", "Items", 70),
            ("total", "Total", 95),
            ("status", "Status", 110),
        ):
            self.orders_tree.heading(cid, text=heading)
            self.orders_tree.column(
                cid, width=w, anchor="center" if cid in ("lines", "status") else "w"
            )

        scroll = ttk.Scrollbar(
            table_card.body, orient="vertical", command=self.orders_tree.yview  # type: ignore[attr-defined]
        )
        self.orders_tree.configure(yscrollcommand=scroll.set)
        self.orders_tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.orders_tree.bind("<<TreeviewSelect>>", self._on_order_select)

        # Receipt Inspector
        receipt_card = make_card(body, padx=20, pady=18)
        receipt_card.configure(width=370)
        receipt_card.pack(side="right", fill="y")
        receipt_card.pack_propagate(False)
        rc = receipt_card.body  # type: ignore[attr-defined]

        self.receipt_header = tk.Label(
            rc,
            text="Order Receipt",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(16, "bold"),
        )
        self.receipt_header.pack(anchor="w")
        self.receipt_meta = tk.Label(
            rc,
            text="Select an order to view receipt details.",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
            wraplength=320,
            justify="left",
        )
        self.receipt_meta.pack(anchor="w", pady=(2, 10))

        self.receipt_status_pill = make_pill(rc, "—", BG_SUBTLE, TEXT_SECONDARY)
        self.receipt_status_pill.pack(anchor="w", pady=(0, 10))

        tk.Frame(rc, bg=BORDER_LIGHT, height=1).pack(fill="x", pady=(0, 10))

        self.receipt_lines_frame = tk.Frame(rc, bg=BG_CARD)
        self.receipt_lines_frame.pack(fill="both", expand=True)

        self.order_feedback = tk.Label(
            rc,
            text="",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(10, "normal"),
            wraplength=320,
            justify="left",
        )
        self.order_feedback.pack(fill="x", pady=(0, 10))

        btns = tk.Frame(rc, bg=BG_CARD)
        btns.pack(fill="x", side="bottom")
        AppleButton(
            btns,
            text="Mark Completed",
            command=self._mark_order_completed,
            variant="primary",
            padx=12,
            pady=9,
            text_size=11,
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))
        AppleButton(
            btns,
            text="Cancel Order",
            command=self._cancel_selected_order,
            variant="danger",
            padx=12,
            pady=9,
            text_size=11,
        ).pack(side="right", fill="x", expand=True)

        return view

    def _refresh_orders_table(self) -> None:
        for row_id in self.orders_tree.get_children():
            self.orders_tree.delete(row_id)

        for order in reversed(self.restaurant.orders):
            self.orders_tree.insert(
                "",
                "end",
                iid=order.order_id,
                values=(
                    order.order_id,
                    order.customer.name,
                    order.table_label(),
                    len(order.items),
                    f"${order.calculate_total():.2f}",
                    order.status,
                ),
            )

        if self.selected_order_id and self.orders_tree.exists(self.selected_order_id):
            self.orders_tree.selection_set(self.selected_order_id)
            self._render_order_receipt(self.selected_order_id)
        elif self.restaurant.orders:
            latest_id = self.restaurant.orders[-1].order_id
            self.orders_tree.selection_set(latest_id)
            self.selected_order_id = latest_id
            self._render_order_receipt(latest_id)

    def _on_order_select(self, _event: tk.Event) -> None:
        sel = self.orders_tree.selection()
        if not sel:
            return
        self.selected_order_id = sel[0]
        self.order_feedback.configure(text="", bg=BG_CARD)
        self._render_order_receipt(sel[0])

    def _render_order_receipt(self, order_id: str) -> None:
        order = self.restaurant.find_order_by_id(order_id)
        for w in self.receipt_lines_frame.winfo_children():
            w.destroy()
        if order is None:
            return

        self.receipt_header.configure(text=f"Receipt • {order.order_id}")
        self.receipt_meta.configure(
            text=f"Guest: {order.customer.name} ({order.customer.customer_id})\n"
            f"{order.table_label()}  •  {order.created_at}"
        )
        s_bg, s_fg = STATUS_STYLES.get(order.status, (BG_SUBTLE, TEXT_SECONDARY))
        self.receipt_status_pill.configure(text=order.status.upper(), bg=s_bg, fg=s_fg)

        for line in order.items:
            row = tk.Frame(self.receipt_lines_frame, bg=BG_CARD, pady=4)
            row.pack(fill="x")
            tk.Label(
                row,
                text=f"{line.menu_item.name} × {line.quantity}",
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(11, "bold"),
            ).pack(side="left")
            tk.Label(
                row,
                text=f"${line.get_subtotal():.2f}",
                bg=BG_CARD,
                fg=TEXT_PRIMARY,
                font=font(11, "bold"),
            ).pack(side="right")

            tk.Label(
                self.receipt_lines_frame,
                text=f"  {type(line.menu_item).__name__} @ ${line.menu_item.calculate_price():.2f} ({line.menu_item.get_pricing_note()})",
                bg=BG_CARD,
                fg=TEXT_MUTED,
                font=font(10, "normal"),
                anchor="w",
            ).pack(fill="x")

        tk.Frame(self.receipt_lines_frame, bg=BORDER_LIGHT, height=1).pack(
            fill="x", pady=10
        )

        if order.discount_applied > 0:
            self._make_summary_row(
                self.receipt_lines_frame,
                "VIP Discount",
                f"-${order.discount_applied:.2f}",
                fg=SUCCESS_FG,
            )
        self._make_summary_row(
            self.receipt_lines_frame, "Total", f"${order.calculate_total():.2f}"
        )
        self._make_summary_row(
            self.receipt_lines_frame,
            "Loyalty Earned",
            f"+{order.points_earned} pts",
            fg=ACCENT_BLUE,
        )

    def _mark_order_completed(self) -> None:
        if not self.selected_order_id:
            return
        try:
            order = self.restaurant.complete_order(self.selected_order_id)
            self.order_feedback.configure(
                text=f"{order.order_id} marked Completed.",
                bg=SUCCESS_BG,
                fg=SUCCESS_FG,
                padx=8,
                pady=6,
            )
            self._refresh_active_view()
        except ValueError as err:
            self.order_feedback.configure(
                text=str(err), bg=DANGER_BG, fg=DANGER_FG, padx=8, pady=6
            )

    def _cancel_selected_order(self) -> None:
        if not self.selected_order_id:
            return
        try:
            order = self.restaurant.cancel_order(self.selected_order_id)
            self.order_feedback.configure(
                text=f"{order.order_id} cancelled and stock restored.",
                bg=WARNING_BG,
                fg=WARNING_FG,
                padx=8,
                pady=6,
            )
            self._refresh_active_view()
        except ValueError as err:
            self.order_feedback.configure(
                text=str(err), bg=DANGER_BG, fg=DANGER_FG, padx=8, pady=6
            )

    # ------------------------------------------------------------------
    # View 4: Polymorphism Lab (Task 3 Live Demonstration)
    # ------------------------------------------------------------------

    def _build_poly_view(self) -> tk.Frame:
        view = tk.Frame(self.content_stage, bg=BG_CANVAS, padx=26, pady=22)

        banner = make_card(view, padx=20, pady=16)
        banner.pack(fill="x", pady=(0, 16))
        b = banner.body  # type: ignore[attr-defined]

        top = tk.Frame(b, bg=BG_CARD)
        top.pack(fill="x")
        left = tk.Frame(top, bg=BG_CARD)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(
            left,
            text="Task 3 — Inheritance & Polymorphism Live Inspector",
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=font(17, "bold"),
        ).pack(anchor="w")
        tk.Label(
            left,
            text=(
                "FoodItem, BeverageItem, and DessertItem all inherit from MenuItem and sit inside one "
                "list[MenuItem] collection.\nIterating in a single for loop invokes each object's "
                "overridden calculate_price() and describe() method."
            ),
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
            justify="left",
        ).pack(anchor="w", pady=(4, 0))

        AppleButton(
            top,
            text="Run Polymorphic Loop",
            command=self._run_poly_demo,
            variant="primary",
            padx=16,
            pady=10,
        ).pack(side="right", padx=(16, 0))

        table_card = make_card(view, padx=0, pady=0)
        table_card.pack(fill="both", expand=True, pady=(0, 14))

        cols = ("id", "name", "class", "base", "rule", "final", "describe")
        self.poly_tree = ttk.Treeview(
            table_card.body,  # type: ignore[attr-defined]
            columns=cols,
            show="headings",
            style="Apple.Treeview",
        )
        for cid, title, w in (
            ("id", "ID", 65),
            ("name", "Item Name", 200),
            ("class", "Runtime Class", 115),
            ("base", "Base Price", 90),
            ("rule", "Overridden Pricing Rule", 165),
            ("final", "calculate_price()", 120),
            ("describe", "describe() Output", 310),
        ):
            self.poly_tree.heading(cid, text=title)
            self.poly_tree.column(cid, width=w, anchor="w")

        self.poly_tree.pack(fill="both", expand=True)

        self.poly_summary_label = tk.Label(
            view,
            text="Click 'Run Polymorphic Loop' to execute the loop and summarize polymorphic pricing.",
            bg=BG_CARD,
            fg=TEXT_SECONDARY,
            font=font(11, "normal"),
            padx=16,
            pady=12,
            anchor="w",
            highlightthickness=1,
            highlightbackground=BORDER_LIGHT,
        )
        self.poly_summary_label.pack(fill="x")

        return view

    def _refresh_poly_table(self) -> None:
        for row_id in self.poly_tree.get_children():
            self.poly_tree.delete(row_id)

        for row in self.restaurant.get_polymorphic_price_report():
            self.poly_tree.insert(
                "",
                "end",
                values=(
                    row["item_id"],
                    row["name"],
                    row["class_name"],
                    row["base_price"],
                    row["pricing_rule"],
                    row["final_price"],
                    row["description"],
                ),
            )

    def _run_poly_demo(self) -> None:
        self._refresh_poly_table()
        total_base = 0.0
        total_poly = 0.0
        class_counts: Dict[str, int] = {}

        for item in self.restaurant.menu_items:
            total_base += item.base_price
            total_poly += item.calculate_price()
            cname = type(item).__name__
            class_counts[cname] = class_counts.get(cname, 0) + 1

        breakdown = ", ".join(f"{k}: {v}" for k, v in class_counts.items())
        self.poly_summary_label.configure(
            text=(
                f"Executed loop over {len(self.restaurant.menu_items)} objects ({breakdown})  •  "
                f"Sum of base prices: ${total_base:.2f}  →  Sum of polymorphic calculate_price(): ${total_poly:.2f}"
            ),
            bg=ACCENT_BLUE_TINT,
            fg="#004085",
        )

    def run(self) -> None:
        """Start the Tkinter event loop."""
        self.root.mainloop()

