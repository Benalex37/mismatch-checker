import lancedb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")


def build_rule_table(rules_file="rules.txt", db_folder="rules_db"):
    """Put each rule (one line) into LanceDB as one chunk."""
    with open(rules_file, encoding="utf-8") as f:
        rules = [line.strip() for line in f if line.strip()]
    vectors = model.encode(rules)
    rows = [{"rule": r, "vector": v} for r, v in zip(rules, vectors)]
    return lancedb.connect(db_folder).create_table("rules", rows, mode="overwrite")


def find_rule(table, query):
    """Return the one rule closest in meaning to the query."""
    hits = table.search(model.encode(query)).limit(1).to_list()
    return hits[0]["rule"]
