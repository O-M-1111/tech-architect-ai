import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.assistant.retrievers import retrieve_for
from app.services.assistant.intent import detector
from app.db.database import SessionLocal

db = SessionLocal()
intent = detector.classify("Why did you recommend this GPU?")
print("intent:", intent.key)


class Ctx:
    gpu_component_id = 6
    component_ids = []
    resolution = "1440p"
    primary_usage = ["Gaming"]
    budget = None
    category = None


facts, citations = retrieve_for(intent.key, db, Ctx())
print(f"facts: {len(facts)}  citations: {len(citations)}")
for f in facts[:6]:
    print(f"  {f.key}: {f.value}")
db.close()
