import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.rag import service

print("Before reindex:")
st = service.status()
print(f"  ready={st['ready']}  chunks={st['chunks']}  reason={st['reason']}")
print(f"  embedding_provider={st['embedding_provider']}  dim={st['embedding_dim']}  backend={st['vector_backend']}")
print()

print("Running reindex...")
res = service.reindex()
print(f"  indexed={res['indexed']}  documents={res['documents']}  chunks={res['chunks']}")
print(f"  duration_ms={res['duration_ms']}")
print()

print("After reindex:")
st = service.status()
print(f"  ready={st['ready']}  chunks={st['chunks']}")
print()

print("Search: 'What socket does an AM5 CPU need?'")
results = service.search("What socket does an AM5 CPU need?", k=3)
for r in results:
    print(f"  [{r.score}] {r.doc_title} - {r.heading}")
    print(f"      {r.text[:120]}...")
print()

print("Search off-topic: 'quantum computing annealing'")
results = service.search("quantum computing annealing", k=3)
print(f"  returned={len(results)}")
