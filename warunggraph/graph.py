"""WarungGraph — connected memory for small shops (warung), powered by Relate.

Every fact lives in ONE persistent Relate store (a single ``.rl`` file).
All answers come from real Cypher traversals over that graph — no LLM,
no API key, no server, no network. Runs offline on any laptop or phone
(via Termux / a hosted Python runtime).

Graph model
-----------
    (Warung)-[:BUYS_FROM]->(Supplier)
    (Supplier)-[:SUPPLIES {price, unit}]->(Product)
    (Product)-[:IN_CATEGORY]->(Category)
    (Product)-[:SUBSTITUTE_FOR]->(Product)
    (Warung)-[:STOCKS {qty, sell_price}]->(Product)
    (Warung)-[:OWES {amount_idr, due}]->(Supplier)

Why a graph (and why Relate)? A warung's real questions are multi-hop:
"my supplier is out of sugar — who else sells it, or what can replace
it, and who do I already owe money to?" That is 2–3 hops through
suppliers, products and debts. In a spreadsheet it is a pile of
VLOOKUPs; in Relate it is one Cypher query, answered in-process in
milliseconds, persisted in a single file the owner can copy, back up
or hand to an agent.
"""

from __future__ import annotations

import os
import relate

STORE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "warung.rl")


def connect(path: str = STORE_PATH):
    """Open the persistent single-file Relate store (created if missing)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return relate.connect(path)


def count_nodes(db) -> int:
    rows = list(db.execute("MATCH (n) RETURN count(n) AS c"))
    return rows[0]["c"] if rows else 0


def stats(db) -> dict:
    """Headline numbers for the UI / CLI."""
    def one(cypher):
        rows = list(db.execute(cypher))
        return rows[0][list(rows[0].keys())[0]] if rows else 0

    return {
        "warungs": one("MATCH (w:Warung) RETURN count(w) AS c"),
        "suppliers": one("MATCH (s:Supplier) RETURN count(s) AS c"),
        "products": one("MATCH (p:Product) RETURN count(p) AS c"),
        "relationships": one("MATCH ()-[r]->() RETURN count(r) AS c"),
        "total_debt_idr": one(
            "MATCH (:Warung)-[o:OWES]->(:Supplier) RETURN coalesce(sum(o.amount_idr), 0) AS c"
        ),
    }


# ---------------------------------------------------------------------------
# Showcase queries — each one is a genuine multi-hop Cypher traversal.
# ---------------------------------------------------------------------------

def alternative_suppliers(db, warung: str, product: str, limit: int = 5) -> list[dict]:
    """Who else can supply `product` (or a substitute) to `warung`?

    Hop 1: warung -> current supplier(s) of the product.
    Hop 2: other suppliers -[:SUPPLIES]-> the same product.
    Hop 3 (fallback): suppliers of a -[:SUBSTITUTE_FOR]-> product.
    Ordered by price, so the cheapest rescue is first.
    """
    cypher = """
    MATCH (w:Warung {name: $warung})
    MATCH (s:Supplier)-[sup:SUPPLIES]->(p:Product {name: $product})
    WHERE NOT (w)-[:BUYS_FROM]->(s)
    RETURN s.name AS supplier, s.phone AS phone, sup.price AS price_idr,
           sup.unit AS unit, p.name AS product, 'same product' AS how
    ORDER BY price_idr ASC LIMIT $limit
    """
    rows = list(db.execute(cypher, {"warung": warung, "product": product, "limit": limit}))
    if rows:
        return rows
    cypher_sub = """
    MATCH (w:Warung {name: $warung})
    MATCH (sub:Product)-[:SUBSTITUTE_FOR]->(p:Product {name: $product})
    MATCH (s:Supplier)-[sup:SUPPLIES]->(sub)
    WHERE NOT (w)-[:BUYS_FROM]->(s)
    RETURN s.name AS supplier, s.phone AS phone, sup.price AS price_idr,
           sup.unit AS unit, sub.name AS product, 'substitute: ' + sub.name AS how
    ORDER BY price_idr ASC LIMIT $limit
    """
    return list(db.execute(cypher_sub, {"warung": warung, "product": product, "limit": limit}))


def debts(db, warung: str | None = None) -> list[dict]:
    """Who owes whom, and how much. Optional filter to one warung."""
    if warung:
        cypher = """
        MATCH (w:Warung {name: $warung})-[o:OWES]->(s:Supplier)
        RETURN w.name AS warung, s.name AS supplier, o.amount_idr AS amount_idr,
               o.due AS due ORDER BY o.amount_idr DESC
        """
        return list(db.execute(cypher, {"warung": warung}))
    cypher = """
    MATCH (w:Warung)-[o:OWES]->(s:Supplier)
    RETURN w.name AS warung, s.name AS supplier, o.amount_idr AS amount_idr,
           o.due AS due ORDER BY o.amount_idr DESC
    """
    return list(db.execute(cypher))


def single_source_products(db) -> list[dict]:
    """Products with only ONE supplier — the stock-out risk list.

    One hop counts suppliers per product; anything with count = 1 is a
    single point of failure for every warung that stocks it.
    """
    cypher = """
    MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
    WITH p, count(s) AS suppliers
    WHERE suppliers = 1
    MATCH (only:Supplier)-[sup:SUPPLIES]->(p)
    MATCH (w:Warung)-[:STOCKS]->(p)
    RETURN p.name AS product, only.name AS only_supplier,
           sup.price AS price_idr, count(DISTINCT w) AS warungs_depending
    ORDER BY warungs_depending DESC
    """
    return list(db.execute(cypher))


def cheapest_supply(db, product: str) -> list[dict]:
    """Every supplier of a product, cheapest first (1-hop price compare)."""
    cypher = """
    MATCH (s:Supplier)-[sup:SUPPLIES]->(p:Product {name: $product})
    RETURN s.name AS supplier, s.phone AS phone, sup.price AS price_idr,
           sup.unit AS unit ORDER BY price_idr ASC
    """
    return list(db.execute(cypher, {"product": product}))


def similar_warungs(db, warung: str, limit: int = 5) -> list[dict]:
    """Warungs that stock the same products (2 hops via shared products).

    Basis for "what sells well next door?" recommendations.
    """
    cypher = """
    MATCH (w:Warung {name: $warung})-[:STOCKS]->(p:Product)<-[:STOCKS]-(other:Warung)
    WHERE other <> w
    RETURN other.name AS warung, count(DISTINCT p) AS shared_products,
           collect(DISTINCT p.name) AS products
    ORDER BY shared_products DESC LIMIT $limit
    """
    return list(db.execute(cypher, {"warung": warung, "limit": limit}))


def full_graph(db, limit: int = 120) -> dict:
    """Nodes + edges for the interactive graph view (bounded)."""
    nodes, edges, seen = [], [], set()
    for row in db.execute(
        "MATCH (n) RETURN n LIMIT $limit", {"limit": limit}
    ):
        node = row["n"]
        if isinstance(node, dict):
            nid, labels, props = node.get("id"), node.get("labels", []), node.get("properties", {})
        else:  # object-style row
            nid, labels, props = getattr(node, "id", None), list(getattr(node, "labels", [])), dict(getattr(node, "properties", {}))
        if nid in seen:
            continue
        seen.add(nid)
        nodes.append({"id": nid, "label": labels[0] if labels else "Node",
                      "name": props.get("name", str(nid))})
    for row in db.execute("MATCH (a)-[r]->(b) RETURN a, r, b LIMIT $limit", {"limit": limit}):
        a, r, b = row["a"], row["r"], row["b"]
        def _id(x):
            return x.get("id") if isinstance(x, dict) else getattr(x, "id", None)
        def _type(x):
            return x.get("type") if isinstance(x, dict) else getattr(x, "type", None)
        edges.append({"from": _id(a), "to": _id(b), "type": _type(r)})
    return {"nodes": nodes, "edges": edges}


def record_purchase(db, warung: str, supplier: str, product: str,
                    amount_idr: int, due: str = "") -> dict:
    """Record a credit purchase: creates the OWES edge (and missing links).

    A write transaction against the persistent store — the graph grows
    with the shop's real life, and the debt answers update immediately.
    """
    db.execute(
        "MATCH (w:Warung {name: $warung}), (s:Supplier {name: $supplier}) "
        "MERGE (w)-[o:OWES]->(s) "
        "ON CREATE SET o.amount_idr = $amount, o.due = $due "
        "ON MATCH SET o.amount_idr = o.amount_idr + $amount",
        {"warung": warung, "supplier": supplier, "amount": amount_idr, "due": due},
    )
    db.execute(
        "MATCH (w:Warung {name: $warung}), (s:Supplier {name: $supplier}) "
        "MERGE (w)-[:BUYS_FROM]->(s)",
        {"warung": warung, "supplier": supplier},
    )
    db.execute(
        "MATCH (s:Supplier {name: $supplier}), (p:Product {name: $product}) "
        "MERGE (s)-[:SUPPLIES]->(p)",
        {"supplier": supplier, "product": product},
    )
    return {"warung": warung, "supplier": supplier, "product": product,
            "amount_idr": amount_idr, "due": due}


def warung_names(db) -> list[str]:
    return [r["name"] for r in db.execute("MATCH (w:Warung) RETURN w.name AS name ORDER BY name")]


def product_names(db) -> list[str]:
    return [r["name"] for r in db.execute("MATCH (p:Product) RETURN p.name AS name ORDER BY name")]


def supplier_names(db) -> list[str]:
    return [r["name"] for r in db.execute("MATCH (s:Supplier) RETURN s.name AS name ORDER BY name")]
