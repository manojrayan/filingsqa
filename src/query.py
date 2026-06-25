"""Ask a single question from the command line.

Usage:
    python -m src.query "What are SBIN's key risk factors?"
"""
import sys
from src.retrieve import get_query_engine


def main():
    if len(sys.argv) < 2:
        print('Usage: python -m src.query "your question"')
        sys.exit(1)

    question = " ".join(sys.argv[1:])
    engine = get_query_engine()
    response = engine.query(question)

    print("\n=== ANSWER ===\n")
    print(response)
    print("\n=== SOURCES ===")
    for node in response.source_nodes:
        meta = node.metadata
        print(f"- {meta.get('company')} {meta.get('fiscal_year')} "
              f"(score={node.score:.3f})")


if __name__ == "__main__":
    main()
