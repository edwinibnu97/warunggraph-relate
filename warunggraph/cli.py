"""WarungGraph CLI demo — seeds the store, then runs the 5 showcase
Cypher queries and prints the answers. The fastest way for a judge
to see Relate working: ``python3 -m warunggraph.cli``.
"""

from __future__ import annotations

from . import graph
from .seed_data import seed


def _idr(n) -> str:
    try:
        return f"Rp {int(n):,}".replace(",", ".")
    except (TypeError, ValueError):
        return str(n)


def _table(title: str, rows: list[dict], cols: list[str]) -> None:
    print(f"\n== {title} ==")
    if not rows:
        print("  (no results)")
        return
    widths = {c: max(len(c), *(len(str(r.get(c, ''))) for r in rows)) for c in cols}
    print("  " + " | ".join(c.ljust(widths[c]) for c in cols))
    print("  " + "-+-".join("-" * widths[c] for c in cols))
    for r in rows:
        print("  " + " | ".join(str(r.get(c, '')).ljust(widths[c]) for c in cols))


def main() -> None:
    db = graph.connect()
    if graph.count_nodes(db) == 0:
        print("Seeding demo data into data/warung.rl ...")
        seed(db)
    s = graph.stats(db)
    print("WarungGraph — connected memory for small shops (Relate, single .rl file)")
    print(f"Warung: {s['warungs']}  Supplier: {s['suppliers']}  Produk: {s['products']}  "
          f"Relasi: {s['relationships']}  Total utang: {_idr(s['total_debt_idr'])}")

    rows = graph.alternative_suppliers(db, "Warung Bu Sari", "Gula Pasir")
    for r in rows:
        r["price_idr"] = _idr(r["price_idr"])
    _table("1. Supplier lain untuk Gula Pasir (Warung Bu Sari kehabisan stok)",
           rows, ["supplier", "phone", "price_idr", "unit", "how"])

    rows = graph.debts(db)
    for r in rows:
        r["amount_idr"] = _idr(r["amount_idr"])
    _table("2. Siapa utang ke siapa?", rows, ["warung", "supplier", "amount_idr", "due"])

    rows = graph.single_source_products(db)
    for r in rows:
        r["price_idr"] = _idr(r["price_idr"])
    _table("3. Produk berisiko — cuma 1 supplier", rows,
           ["product", "only_supplier", "price_idr", "warungs_depending"])

    rows = graph.cheapest_supply(db, "Kopi Tubruk")
    for r in rows:
        r["price_idr"] = _idr(r["price_idr"])
    _table("4. Harga Kopi Tubruk termurah di mana?", rows, ["supplier", "phone", "price_idr", "unit"])

    rows = graph.similar_warungs(db, "Warung Bu Sari")
    _table("5. Warung yang jual barang sama (2 hop via produk)",
           rows, ["warung", "shared_products", "products"])

    print("\nStore: data/warung.rl (single persistent Relate file — inspect it with:")
    print("  relate --database ./data/warung.rl \"MATCH (n) RETURN count(n) AS nodes\")")
    print("Web UI: python3 -m warunggraph.app  ->  http://localhost:8000")


if __name__ == "__main__":
    main()
