from fuzzywuzzy import fuzz

def detect_schema_drift(old_schema: set, new_schema: set) -> bool:
    ratio = fuzz.ratio("".join(sorted(old_schema)), "".join(sorted(new_schema)))
    return ratio < 90
