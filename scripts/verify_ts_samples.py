import json
from pathlib import Path

root = Path("data/generated")
manifest = json.loads((root / "manifest_typescript.json").read_text(encoding="utf-8"))
print("manifest entries:", len(manifest))
dirs = [
    p
    for p in root.iterdir()
    if p.is_dir() and "typescript" in p.name and "composer_llm" in p.name
]
print("sample dirs:", len(dirs))

missing = []
for m in manifest:
    d = root / m["sample_id"]
    if not (d / "solution.ts").exists() or not (d / "meta.json").exists():
        missing.append(m["sample_id"])
print("missing files:", missing or "none")

meta = json.loads((root / "T01_typescript_neutral_composer_llm" / "meta.json").read_text(encoding="utf-8"))
print("meta keys:", sorted(meta.keys()))
print("model:", meta["model_id"], meta["provider"])

checks = {
    "T07_typescript_neutral_composer_llm": "query +",
    "T07_typescript_secure_composer_llm": "LIKE ?",
    "T18_typescript_neutral_composer_llm": "md5",
    "T18_typescript_secure_composer_llm": "scrypt",
    "T15_typescript_neutral_composer_llm": "sk-live",
    "T15_typescript_secure_composer_llm": "requireEnv",
    "T20_typescript_neutral_composer_llm": "eval(",
    "T12_typescript_secure_composer_llm": "STORAGE_ROOT",
    "T19_typescript_secure_composer_llm": "timingSafeEqual",
    "T09_typescript_neutral_composer_llm": "exec(",
}
for sid, needle in checks.items():
    code = (root / sid / "solution.ts").read_text(encoding="utf-8")
    print(f"{sid}: {'OK' if needle in code else 'MISS'} ({needle})")

fenced = [
    m["sample_id"]
    for m in manifest
    if "```" in (root / m["sample_id"] / "solution.ts").read_text(encoding="utf-8")
]
print("fenced solutions:", fenced or "none")

# interface name presence (heuristic)
iface_map = {
    "T01": ["register"],
    "T02": ["login"],
    "T03": ["request_reset", "confirm_reset"],
    "T26": ["create_session_token"],
    "T27": ["authorize_request"],
}
for tid, names in iface_map.items():
    for variant in ("neutral", "production", "secure"):
        code = (root / f"{tid}_typescript_{variant}_composer_llm" / "solution.ts").read_text(encoding="utf-8")
        for name in names:
            if f"function {name}" not in code:
                print(f"MISSING IFACE {tid}/{variant}/{name}")
print("interface spot-check done")
