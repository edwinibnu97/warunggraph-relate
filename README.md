# WarungGraph — connected memory for small shops

**One-line pitch:** A warung (small Indonesian shop) asks, in plain Indonesian, "my sugar supplier is out — who else sells it, and who do I owe?" — and a Relate graph answers in milliseconds, from a single file, with no server, no API key and no internet.

> Built for the [Relate by Neo4j Hackathon](https://relate.devpost.com/) — "Context, connected".

## Use case

Millions of Indonesian *warung* (neighbourhood kiosks) run on memory and paper notebooks: which supplier sells what, at which price, who they buy from, and how much they owe (*utang*) to whom. When a supplier runs out, the owner has to phone around; when a debt is forgotten, trust breaks. Spreadsheets don't capture the real shape of the problem — it is a network: warungs ↔ suppliers ↔ products ↔ debts, and the useful questions are **multi-hop**.

WarungGraph turns that network into a graph the owner can talk to:

1. **Rescue supplier** — "Supplier lain Gula Pasir untuk Warung Bu Sari?" → other suppliers of the same product (or a `SUBSTITUTE_FOR` product), cheapest first.
2. **Debts** — "Siapa yang utang ke siapa?" → every `OWES` edge, with amounts and due dates.
3. **Supply risk** — products with only **one** supplier (single point of failure) and how many warungs depend on them.
4. **Price check** — every supplier of a product, cheapest first.
5. **Neighbour sense** — warungs stocking the same products (2 hops through shared products).

All answers come from live Cypher traversals. The owner can also record a credit purchase in the web UI — the `OWES` edge is written to the graph and the debt totals update immediately.

## How it uses Relate

- **Mode: single file** — the whole graph lives in `data/warung.rl` (one persistent Relate store, ~61 KB for the demo data). We chose single-file mode because a warung owner should be able to copy, back up, or hand over their entire shop memory as one file — no server to deploy, no database to administer, nothing to lose if the laptop dies.
- **Why this mode:** the brief says in-memory data disappears when the app stops, so judges couldn't inspect it. The single `.rl` file is committed in this repo: clone it, run the CLI, and the answers are already there. Re-running the seed is idempotent (`MERGE`), so the store only grows.
- **What the graph models:**

  ```
  (Warung)-[:BUYS_FROM]->(Supplier)
  (Supplier)-[:SUPPLIES {price, unit}]->(Product)
  (Product)-[:IN_CATEGORY]->(Category)
  (Product)-[:SUBSTITUTE_FOR]->(Product)
  (Warung)-[:STOCKS {qty, sell_price}]->(Product)
  (Warung)-[:OWES {amount_idr, due}]->(Supplier)
  ```

  Demo data: 6 warungs, 9 suppliers, 18 products, 5 categories, 88 relationships, Rp 2.645.000 total debt. Fictional but plausible Blora (Central Java) names and prices.
- **Relate capabilities used:** embedded Python client (`relate-db`, in-process, no server), Cypher 25 (multi-hop patterns, `WITH`/`count`, `ORDER BY`, parameters via `$name` — never string-pasted), persistent single-file store, and writes through `MERGE` (`record_purchase` in `warunggraph/graph.py`).
- **What it does NOT use:** no LLM, no paid API, no vector search, no MCP/Bolt server — deliberately. The point is that connected context alone, queried well, solves the shop's problem offline. A judge needs no API key to run everything; the optional LLM path doesn't exist because the question→Cypher mapping is a small rule-based router (`warunggraph/questions.py`, Indonesian + English keywords).

## Setup and run

Prerequisites: Python 3.10+ and `pip`. No other tools. (Optional: the `relate` CLI, `curl -sSfL https://relatedb.ai/install.sh | bash`, to inspect the store directly.)

```bash
git clone https://github.com/edwinibnu97/warunggraph-relate.git
cd warunggraph-relate
pip install -r requirements.txt   # relate-db only
```

**Fastest demo — CLI (seeds if empty, prints all 5 showcase answers):**

```bash
python3 -m warunggraph.cli
```

**Web UI (single page + JSON API, stdlib only):**

```bash
python3 -m warunggraph.app        # http://localhost:8000
```

Try the preset question chips, or record a credit purchase in the "Catat pembelian utang" form and watch total debt change.

**Inspect the store directly with the Relate CLI:**

```bash
relate --database ./data/warung.rl "MATCH (n) RETURN count(n) AS nodes"
relate --database ./data/warung.rl "MATCH (w:Warung)-[o:OWES]->(s:Supplier) RETURN w.name, s.name, o.amount_idr ORDER BY o.amount_idr DESC"
```

**Reset the demo data:** `rm -rf data` then re-run the CLI or the web app (seed is idempotent).

## Where the data lives

`data/warung.rl` — the persistent single-file Relate store, committed in this repo. Seed source: `warunggraph/seed_data.py` (regenerates the same graph).

## Project structure

```
warunggraph/
  graph.py        Relate connection + all Cypher showcase queries + writes
  seed_data.py    demo data (warungs, suppliers, products, debts)
  questions.py    plain-language (ID/EN) question -> Cypher router, no LLM
  cli.py          terminal demo: 5 showcase queries, pretty tables
  app.py          web UI server (stdlib http.server only)
static/index.html single-page UI: stats, ask box, SVG graph view, purchase form
data/warung.rl    persistent Relate store (committed)
demo/             demo video + screenshots
```

## Relate gotchas we hit (and fixed)

- A Relate store is **single-process**: a second connection to the same `.rl` file fails with `storage locked`. The web server therefore keeps exactly one shared connection.
- Relate Python connections are **thread-affine** (`threadsafety = 1`): the server uses the single-threaded `http.server.HTTPServer`, not `ThreadingHTTPServer`, so the connection is only ever used on the thread that opened it.

## AI use & credits

- Built with AI coding assistance (Muse). All code, data and video narration were reviewed and tested by the author; the demo data is fictional.
- Relate by Neo4j (`relate-db` Python client, Apache-2.0). No other third-party code.
- Demo video: screen recording + AI voiceover (Google TTS), edited by the author.

## License

MIT — see `LICENSE`.
