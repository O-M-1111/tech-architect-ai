import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.performance_engine import engine
from app.db.database import SessionLocal

db = SessionLocal()
r = engine.estimate(db, [1, 4, 9, 11], "1440p", ["Gaming"])
print("score:", r["performance_score"], "| tier:", r["tier"], "| method:", r["method"])
print()
for c in r["contributions"]:
    print(f"  {c['label']:10s} raw={c['raw']:>6}  weight={c['weight']}  weighted={c['weighted']}")
print()
print("Why:", r["contributions"][0]["reason"])
db.close()
