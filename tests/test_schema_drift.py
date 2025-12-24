from ingestion.schema_drift import detect_schema_drift

def test_schema_drift_detected():
    assert detect_schema_drift({"a","b"},{"x","y"}) is True
