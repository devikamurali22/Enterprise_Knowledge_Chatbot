from src.config import DATA_DIR
from src.vector_store import build_index

if __name__ == "__main__":
    count = build_index(DATA_DIR, reset=True)
    print(f"Indexed {count} chunks from {DATA_DIR}")
