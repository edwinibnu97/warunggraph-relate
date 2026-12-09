"""Seed data: a small, realistic network of warungs (small shops) in
Blora, Central Java, Indonesia — their suppliers, products and debts.

Fictional but plausible names/prices in Indonesian rupiah (IDR).
All amounts are illustrative demo data, not real people or businesses.
"""

WARUNGS = [
    {"name": "Warung Bu Sari", "area": "Blora Kota", "phone": "0812-0001"},
    {"name": "Warung Kopi Pakde", "area": "Jepon", "phone": "0812-0002"},
    {"name": "Toko Kelontong Mbak Rina", "area": "Cepu", "phone": "0812-0003"},
    {"name": "Warung Makan Sederhana", "area": "Blora Kota", "phone": "0812-0004"},
    {"name": "Depot Es Teh Solo", "area": "Randublatung", "phone": "0812-0005"},
    {"name": "Warung Sembako Barokah", "area": "Ngawen", "phone": "0812-0006"},
]

SUPPLIERS = [
    {"name": "Grosir Beras Jaya", "area": "Blora Kota", "phone": "0813-1001"},
    {"name": "Distributor Kopi Lawu", "area": "Cepu", "phone": "0813-1002"},
    {"name": "Agen Gula Aren Gunung", "area": "Jepon", "phone": "0813-1003"},
    {"name": "Pabrik Mie Nusantara", "area": "Semarang", "phone": "0813-1004"},
    {"name": "Peternakan Telur Ayem", "area": "Ngawen", "phone": "0813-1005"},
    {"name": "Kulakan Minyak Sari", "area": "Blora Kota", "phone": "0813-1006"},
    {"name": "Toko Bahan Pokok Murah", "area": "Randublatung", "phone": "0813-1007"},
    {"name": "Pengepul Singkong Tani", "area": "Jepon", "phone": "0813-1008"},
    {"name": "Grosir Sembako Sejahtera", "area": "Blora Kota", "phone": "0813-1009"},
]

# (product, category)
PRODUCTS = [
    ("Beras Premium", "Sembako"), ("Beras Medium", "Sembako"),
    ("Gula Pasir", "Sembako"), ("Gula Aren", "Sembako"),
    ("Minyak Goreng", "Sembako"), ("Telur Ayam", "Sembako"),
    ("Mie Instan Goreng", "Makanan"), ("Mie Instan Kuah", "Makanan"),
    ("Kopi Tubruk", "Minuman"), ("Kopi Robusta", "Minuman"),
    ("Teh Melati", "Minuman"), ("Es Teh Gula Batu", "Minuman"),
    ("Singkong Goreng", "Camilan"), ("Kerupuk", "Camilan"),
    ("Kecap Manis", "Bumbu"), ("Saus Sambal", "Bumbu"),
    ("Garam", "Bumbu"), ("Bawang Merah", "Bumbu"),
]

# (supplier, product, price_idr, unit)
SUPPLIES = [
    ("Grosir Beras Jaya", "Beras Premium", 13500, "kg"),
    ("Grosir Beras Jaya", "Beras Medium", 11500, "kg"),
    ("Toko Bahan Pokok Murah", "Beras Premium", 14200, "kg"),
    ("Toko Bahan Pokok Murah", "Beras Medium", 11800, "kg"),
    ("Toko Bahan Pokok Murah", "Gula Pasir", 17500, "kg"),
    ("Toko Bahan Pokok Murah", "Garam", 12000, "kg"),
    ("Agen Gula Aren Gunung", "Gula Aren", 22000, "kg"),
    ("Agen Gula Aren Gunung", "Gula Pasir", 18000, "kg"),
    ("Distributor Kopi Lawu", "Kopi Tubruk", 45000, "kg"),
    ("Distributor Kopi Lawu", "Kopi Robusta", 52000, "kg"),
    ("Distributor Kopi Lawu", "Teh Melati", 28000, "kg"),
    ("Pabrik Mie Nusantara", "Mie Instan Goreng", 3200, "pcs"),
    ("Pabrik Mie Nusantara", "Mie Instan Kuah", 3000, "pcs"),
    ("Pabrik Mie Nusantara", "Saus Sambal", 15000, "btl"),
    ("Peternakan Telur Ayem", "Telur Ayam", 26000, "kg"),
    ("Kulakan Minyak Sari", "Minyak Goreng", 38000, "L"),
    ("Toko Bahan Pokok Murah", "Minyak Goreng", 39500, "L"),
    ("Kulakan Minyak Sari", "Kecap Manis", 18000, "btl"),
    ("Pengepul Singkong Tani", "Singkong Goreng", 8000, "kg"),
    ("Pengepul Singkong Tani", "Bawang Merah", 32000, "kg"),
    ("Toko Bahan Pokok Murah", "Kerupuk", 9000, "pcs"),
    ("Toko Bahan Pokok Murah", "Es Teh Gula Batu", 6000, "pcs"),
    # The "rescue" supplier: NOT a regular supplier of Warung Bu Sari,
    # so the substitute-fallback query can find it (Beras Medium, Gula Pasir)
    ("Grosir Sembako Sejahtera", "Beras Medium", 12100, "kg"),
    ("Grosir Sembako Sejahtera", "Gula Pasir", 17800, "kg"),
    ("Grosir Sembako Sejahtera", "Kopi Tubruk", 47000, "kg"),
    # Single-source risks (deliberate): only ONE supplier each
    ("Distributor Kopi Lawu", "Teh Melati", 28000, "kg"),  # dup guard below
    ("Peternakan Telur Ayem", "Telur Ayam", 26000, "kg"),
]

# (product_a, product_b): a can substitute for b
SUBSTITUTES = [
    ("Beras Medium", "Beras Premium"),
    ("Gula Aren", "Gula Pasir"),
    ("Kopi Robusta", "Kopi Tubruk"),
    ("Mie Instan Kuah", "Mie Instan Goreng"),
]

# (warung, supplier): regular buying relationship
BUYS_FROM = [
    ("Warung Bu Sari", "Grosir Beras Jaya"),
    ("Warung Bu Sari", "Toko Bahan Pokok Murah"),
    ("Warung Bu Sari", "Peternakan Telur Ayem"),
    ("Warung Kopi Pakde", "Distributor Kopi Lawu"),
    ("Warung Kopi Pakde", "Agen Gula Aren Gunung"),
    ("Toko Kelontong Mbak Rina", "Toko Bahan Pokok Murah"),
    ("Toko Kelontong Mbak Rina", "Pabrik Mie Nusantara"),
    ("Warung Makan Sederhana", "Grosir Beras Jaya"),
    ("Warung Makan Sederhana", "Kulakan Minyak Sari"),
    ("Warung Makan Sederhana", "Pabrik Mie Nusantara"),
    ("Depot Es Teh Solo", "Toko Bahan Pokok Murah"),
    ("Depot Es Teh Solo", "Agen Gula Aren Gunung"),
    ("Warung Sembako Barokah", "Grosir Beras Jaya"),
    ("Warung Sembako Barokah", "Kulakan Minyak Sari"),
    ("Warung Sembako Barokah", "Peternakan Telur Ayem"),
    ("Warung Sembako Barokah", "Pengepul Singkong Tani"),
]

# (warung, product, qty_on_hand, sell_price_idr)
STOCKS = [
    ("Warung Bu Sari", "Beras Premium", 120, 15000),
    ("Warung Bu Sari", "Telur Ayam", 30, 29000),
    ("Warung Bu Sari", "Gula Pasir", 25, 19000),
    ("Warung Kopi Pakde", "Kopi Tubruk", 15, 52000),
    ("Warung Kopi Pakde", "Gula Aren", 10, 25000),
    ("Warung Kopi Pakde", "Teh Melati", 8, 32000),
    ("Toko Kelontong Mbak Rina", "Mie Instan Goreng", 200, 3800),
    ("Toko Kelontong Mbak Rina", "Mie Instan Kuah", 180, 3600),
    ("Toko Kelontong Mbak Rina", "Beras Medium", 60, 13000),
    ("Warung Makan Sederhana", "Beras Premium", 90, 15000),
    ("Warung Makan Sederhana", "Minyak Goreng", 20, 42000),
    ("Warung Makan Sederhana", "Kecap Manis", 12, 21000),
    ("Depot Es Teh Solo", "Es Teh Gula Batu", 150, 7000),
    ("Depot Es Teh Solo", "Gula Aren", 12, 25000),
    ("Depot Es Teh Solo", "Teh Melati", 10, 32000),
    ("Warung Sembako Barokah", "Beras Medium", 80, 13000),
    ("Warung Sembako Barokah", "Telur Ayam", 25, 29000),
    ("Warung Sembako Barokah", "Singkong Goreng", 20, 10000),
    ("Warung Sembako Barokah", "Bawang Merah", 8, 36000),
]

# (warung, supplier, amount_idr, due_date) — "utang" (credit debts)
OWES = [
    ("Warung Bu Sari", "Grosir Beras Jaya", 850000, "2026-12-15"),
    ("Warung Kopi Pakde", "Distributor Kopi Lawu", 420000, "2026-12-12"),
    ("Warung Kopi Pakde", "Agen Gula Aren Gunung", 150000, "2026-12-20"),
    ("Toko Kelontong Mbak Rina", "Pabrik Mie Nusantara", 640000, "2026-12-18"),
    ("Warung Makan Sederhana", "Kulakan Minyak Sari", 310000, "2026-12-11"),
    ("Warung Sembako Barokah", "Peternakan Telur Ayem", 275000, "2026-12-14"),
]


def seed(db) -> dict:
    """Load all seed data into the Relate store (idempotent via MERGE)."""
    for w in WARUNGS:
        db.execute("MERGE (w:Warung {name: $name}) SET w.area=$area, w.phone=$phone",
                   {"name": w["name"], "area": w["area"], "phone": w["phone"]})
    for s in SUPPLIERS:
        db.execute("MERGE (s:Supplier {name: $name}) SET s.area=$area, s.phone=$phone",
                   {"name": s["name"], "area": s["area"], "phone": s["phone"]})
    for name, cat in PRODUCTS:
        db.execute("MERGE (c:Category {name: $cat})", {"cat": cat})
        db.execute("MERGE (p:Product {name: $name}) "
                   "WITH p MATCH (c:Category {name: $cat}) MERGE (p)-[:IN_CATEGORY]->(c)",
                   {"name": name, "cat": cat})
    seen_supply = set()
    for supplier, product, price, unit in SUPPLIES:
        key = (supplier, product)
        if key in seen_supply:
            continue
        seen_supply.add(key)
        db.execute(
            "MATCH (s:Supplier {name: $supplier}), (p:Product {name: $product}) "
            "MERGE (s)-[r:SUPPLIES]->(p) SET r.price=$price, r.unit=$unit",
            {"supplier": supplier, "product": product, "price": price, "unit": unit})
    for a, b in SUBSTITUTES:
        db.execute(
            "MATCH (x:Product {name: $a}), (y:Product {name: $b}) "
            "MERGE (x)-[:SUBSTITUTE_FOR]->(y)", {"a": a, "b": b})
    for warung, supplier in BUYS_FROM:
        db.execute(
            "MATCH (w:Warung {name: $warung}), (s:Supplier {name: $supplier}) "
            "MERGE (w)-[:BUYS_FROM]->(s)", {"warung": warung, "supplier": supplier})
    for warung, product, qty, price in STOCKS:
        db.execute(
            "MATCH (w:Warung {name: $warung}), (p:Product {name: $product}) "
            "MERGE (w)-[r:STOCKS]->(p) SET r.qty=$qty, r.sell_price=$price",
            {"warung": warung, "product": product, "qty": qty, "price": price})
    for warung, supplier, amount, due in OWES:
        db.execute(
            "MATCH (w:Warung {name: $warung}), (s:Supplier {name: $supplier}) "
            "MERGE (w)-[o:OWES]->(s) SET o.amount_idr=$amount, o.due=$due",
            {"warung": warung, "supplier": supplier, "amount": amount, "due": due})
    from .graph import stats
    return stats(db)
