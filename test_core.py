import core

def test_detect_and_fix():
    db = core.connect(":memory:"); core.reset(db)
    faults = core.detect(db)
    assert sorted(f["order"] for f in faults) == ["A2", "A3", "A4", "A5"]
    first = faults[0]
    assert core.apply_fix(db, first) and not core.apply_fix(db, first)
    while core.detect(db):
        core.apply_fix(db, core.detect(db)[0])
