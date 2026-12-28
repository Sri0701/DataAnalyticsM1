from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_PATH = BASE_DIR / "docs" / "erd.png"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(16, 10), dpi=220)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")
fig.patch.set_facecolor("#F7F8F7")

FOREST = "#18342F"
SLATE = "#3B4A47"
MUTED = "#6A7572"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#CBD3D0"
WARN_BORDER = "#9E4747"
WARN_BG = "#FDF6F6"

def draw_table(x, y, w, h, title, cols, accent=FOREST, bg=CARD_BG, border=CARD_BORDER):
    # Card
    card = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.4,rounding_size=1.2",
        facecolor=bg, edgecolor=border, linewidth=1.3
    )
    ax.add_patch(card)

    # Header bar
    hdr_h = 4.2
    hdr = FancyBboxPatch(
        (x, y + h - hdr_h), w, hdr_h,
        boxstyle="round,pad=0.4,rounding_size=1.0",
        facecolor=accent, edgecolor=accent, linewidth=0
    )
    ax.add_patch(hdr)
    ax.text(x + 1.0, y + h - hdr_h / 2, title, color="white",
            fontsize=9.5, fontweight="bold", va="center")

    # Columns
    start_y = y + h - hdr_h - 2.3
    step = 2.4
    for i, col in enumerate(cols):
        cy = start_y - i * step
        if cy < y + 0.8:
            break
        weight = "bold" if "(PK)" in col or "(FK)" in col else "normal"
        ax.text(x + 1.0, cy, col, color=SLATE, fontsize=8.0,
                fontweight=weight, va="center", family="DejaVu Sans")

# Title & subtitle
ax.text(3, 96.5, "Enterprise Data Intelligence — Module 1 ERD",
        fontsize=17, fontweight="bold", color=FOREST, va="top")
ax.text(3, 92.8, "Separated by ID namespace: Synthetic (SYN_*) tables are linked; Olist tables remain unlinked due to 100% key mismatch.",
        fontsize=9.5, color=MUTED, va="top")

# Group labels
ax.text(3, 87.5, "CLUSTER A: SYNTHETIC COMMERCE & MARKETING (FK / LOGICAL LINKS)",
        fontsize=9, fontweight="bold", color=FOREST)
ax.text(72, 87.5, "CLUSTER B: OLIST CRM (UNLINKED)",
        fontsize=9, fontweight="bold", color=WARN_BORDER)

# Tables: (key: (x, y, w, h, title, cols, is_olist))
tables = {
    "products": (
        3, 56, 24, 28,
        "synthetic_product_bridge",
        ["PK  product_id", "seller_id", "product_category", "reference_list_price"],
        False
    ),
    "orders": (
        34, 56, 28, 28,
        "synthetic_order_bridge",
        ["PK  order_id", "customer_id", "order_date", "order_status",
         "order_gross_value", "seller_id", "FK  product_id", "quantity"],
        False
    ),
    "attribution": (
        34, 16, 28, 28,
        "campaign_attribution",
        ["PK/FK  order_id", "customer_id", "campaign_id (logical)",
         "conversion_date", "attribution_model", "attributed_order_value"],
        False
    ),
    "refunds": (
        67, 56, 27, 28,
        "refunds_returns",
        ["PK  return_id", "FK  order_id", "FK  product_id", "seller_id",
         "return_date", "return_quantity", "refund_amount", "refund_status"],
        False
    ),
    "spend": (
        3, 16, 24, 28,
        "marketing_campaign_spend",
        ["PK  campaign_id", "PK  report_date", "channel", "impressions",
         "clicks", "spend", "platform_conversion_factor"],
        False
    ),
    "inventory": (
        3, 4, 24, 9.5,
        "inventory_snapshots",
        ["PK  product_id, snapshot_date, warehouse_id", "stock_quantity"],
        False
    ),
    "cost": (
        34, 4, 28, 9.5,
        "product_cost_history",
        ["PK  product_id, effective_date, supplier_id", "unit_cost"],
        False
    ),
    "olist_cust": (
        70, 32, 27, 17,
        "olist_customers_dataset",
        ["PK  customer_id", "customer_unique_id", "customer_city", "customer_state"],
        True
    ),
    "olist_deals": (
        70, 10, 27, 17,
        "olist_closed_deals_dataset",
        ["PK  mql_id", "seller_id", "won_date", "declared_monthly_revenue"],
        True
    ),
}

for _, (x, y, w, h, title, cols, is_olist) in tables.items():
    draw_table(
        x, y, w, h, title, cols,
        accent=WARN_BORDER if is_olist else FOREST,
        bg=WARN_BG if is_olist else CARD_BG,
        border=WARN_BORDER if is_olist else CARD_BORDER
    )

def arrow(x1, y1, x2, y2, label="", dashed=False, color=FOREST):
    style = "--" if dashed else "-"
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, linestyle=style, shrinkA=2, shrinkB=2)
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 1.6
        ax.text(mx, my, label, fontsize=8, fontweight="bold", color=color,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.15", facecolor="#F7F8F7", edgecolor="none"))

# Relationships inside Cluster A
arrow(27, 70, 34, 70, "1 : N")                  # products -> orders
arrow(48, 56, 48, 44, "1 : 1")                  # orders -> attribution
arrow(62, 70, 67, 70, "1 : N")                  # orders -> refunds
arrow(27, 30, 34, 30, "logical", dashed=True)   # spend -> attribution
arrow(15, 56, 15, 13.5, "1 : N")                # products -> inventory
arrow(27, 62, 34, 11, "1 : N")                  # products -> cost

# Footnote
ax.text(
    3, 1.3,
    "Note: Foreign keys are enforced in SQL only within Cluster A. No lines connect Cluster A to Cluster B due to 0% overlapping IDs.",
    fontsize=8.3, style="italic", color=MUTED
)

plt.tight_layout()
plt.savefig(OUT_PATH, dpi=220, bbox_inches="tight", facecolor=fig.get_facecolor())
print(f"Saved ERD to: {OUT_PATH}")