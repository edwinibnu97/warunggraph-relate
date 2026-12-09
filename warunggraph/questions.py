"""Plain-language questions -> Cypher. No LLM, no API key.

A warung owner types (in Indonesian or English) e.g.
"supplier lain gula pasir" or "siapa yang utang ke siapa" and this
maps the keywords to one of the real Cypher showcase queries in
graph.py. Every answer still comes from a live graph traversal.
"""

from __future__ import annotations

from . import graph


def _contains(text: str, *words: str) -> bool:
    return any(w in text for w in words)


def answer(db, question: str) -> dict:
    """Return {'title', 'cypher', 'rows', 'hint'} for a question."""
    q = (question or "").lower().strip()
    warungs = graph.warung_names(db)
    products = graph.product_names(db)

    warung = next((w for w in warungs if w.lower() in q), None)
    product = next((p for p in products if p.lower() in q), None)
    # also match by short product word, e.g. "gula" -> Gula Pasir
    if not product:
        for p in products:
            if any(word in q for word in p.lower().split() if len(word) > 3):
                product = p
                break
    warung = warung or "Warung Bu Sari"
    product = product or "Gula Pasir"

    if _contains(q, "utang", "hutang", "debt", "owe", "bayar"):
        rows = graph.debts(db, warung if warung in q else None)
        return {"title": f"Utang (who owes whom){' — ' + warung if warung in q else ' — semua warung'}",
                "cypher": "MATCH (w:Warung)-[o:OWES]->(s:Supplier) RETURN w.name, s.name, o.amount_idr, o.due",
                "rows": rows,
                "hint": "OWES edges — total utang across all warungs shown in the header."}

    if _contains(q, "risiko", "risk", "habis", "stock-out", "stockout", "cuma satu", "satu supplier", "single"):
        rows = graph.single_source_products(db)
        return {"title": "Produk berisiko: cuma 1 supplier (single point of failure)",
                "cypher": "MATCH (s:Supplier)-[:SUPPLIES]->(p:Product) WITH p, count(s) AS n WHERE n = 1 RETURN p",
                "rows": rows,
                "hint": "If that one supplier stops, every warung stocking it is stuck."}

    if _contains(q, "termurah", "murah", "cheapest", "harga", "price", "banding"):
        rows = graph.cheapest_supply(db, product)
        return {"title": f"Harga {product} di semua supplier — termurah dulu",
                "cypher": "MATCH (s:Supplier)-[sup:SUPPLIES]->(p:Product {name: $product}) RETURN s.name, sup.price ORDER BY sup.price",
                "rows": rows,
                "hint": "1-hop price comparison straight from SUPPLIES edges."}

    if _contains(q, "mirip", "sama", "tetangga", "similar", "jual"):
        rows = graph.similar_warungs(db, warung)
        return {"title": f"Warung yang jual barang sama seperti {warung}",
                "cypher": "MATCH (w:Warung)-[:STOCKS]->(p:Product)<-[:STOCKS]-(other:Warung) RETURN other.name, count(p)",
                "rows": rows,
                "hint": "2 hops through shared products — 'what sells next door?'."}

    # default: alternative supplier (the hero query)
    rows = graph.alternative_suppliers(db, warung, product)
    return {"title": f"Supplier lain untuk {product} (bukan langganan {warung})",
            "cypher": "MATCH (s:Supplier)-[:SUPPLIES]->(p:Product {name: $product}) WHERE NOT (w)-[:BUYS_FROM]->(s) RETURN s.name, sup.price ORDER BY sup.price",
            "rows": rows,
            "hint": "Multi-hop rescue: same product first, then SUBSTITUTE_FOR products."}


PRESET_QUESTIONS = [
    "Supplier lain Gula Pasir untuk Warung Bu Sari?",
    "Siapa yang utang ke siapa?",
    "Produk apa yang cuma punya 1 supplier?",
    "Harga Kopi Tubruk termurah di mana?",
    "Warung mana yang jual barang sama seperti Warung Bu Sari?",
]
