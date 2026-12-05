"""Controlled, traceable changes to the knowledge base."""
import copy, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from .data_loader import DATA_DIR, FILES, load_raw
from .validation import validate
from .prolog_export import export

def upsert_course(raw, code, name, credits, offered, description):
    new = copy.deepcopy(raw)
    items = new["courses"]["courses"]
    code = code.strip()
    if not code:
        raise ValueError("Course code is required.")
    old = next((c for c in items if c["code"] == code), None)
    record = dict(old or {"code": code, "sources": [], "credit_basis": ""})
    if not old or old.get("credits") != credits:
        record["credits_status"] = "unknown" if credits is None else "confirmed"
        record["credit_basis"] = "Set by administrator (see change log)"
    record.update(name=name.strip(), credits=credits, offered=offered or None, description=description.strip())
    if old:
        items[items.index(old)] = record
    else:
        items.append(record)
    return new

def set_prerequisites(raw, program, course, requires, corequisites, min_credits):
    new = copy.deepcopy(raw)
    items = [i for i in new["prerequisites"]["prerequisites"] if (i["program"], i["course"]) != (program, course)]
    if requires or corequisites or min_credits:
        items.append({"program": program, "course": course, "requires": requires, "corequisites": corequisites,
                      "min_completed_credits": min_credits, "source": "Set by administrator (see change log)"})
    new["prerequisites"]["prerequisites"] = items
    return new

def set_graduation_rules(raw, totals, min_gpa, loads):
    new = copy.deepcopy(raw)
    for req in new["graduation_requirements"]["requirements"]:
        if req["program"] in totals and totals[req["program"]] != req["total_credits"]:
            req["total_credits"] = totals[req["program"]]
            req["total_source"] = "Set by administrator (see change log)"
    new["academic_rules"]["graduation"]["min_gpa"] = min_gpa
    new["academic_rules"]["planning"]["load"] = loads
    return new

def set_program_description(raw, program, description):
    new = copy.deepcopy(raw)
    for p in new["programs"]["programs"]:
        if p["id"] == program:
            p["description"] = description
    return new

def import_bundle(raw, bundle):
    """bundle: {file name: file content} replacing whole knowledge files."""
    if not isinstance(bundle, dict) or not bundle or set(bundle) - set(FILES):
        raise ValueError("Bundle keys must be among: " + ", ".join(FILES))
    new = copy.deepcopy(raw)
    new.update(copy.deepcopy(bundle))
    return new

def changed_files(old, new):
    return [f for f in FILES if old[f] != new[f]]

def publish(new, editor, reason, data_dir=DATA_DIR, prolog_path=None):
    """Validate, back up, write, log and regenerate the Prolog facts."""
    if not editor.strip() or not reason.strip():
        raise ValueError("Editor name and reason (with source document) are required.")
    errors, _ = validate(new)
    if errors:
        raise ValueError("Not published:\n- " + "\n- ".join(errors))
    data_dir = Path(data_dir)
    changed = changed_files(load_raw(data_dir), new)
    if not changed:
        raise ValueError("There are no changes to publish.")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = data_dir / "history" / stamp
    backup.mkdir(parents=True)
    for f in changed:
        shutil.copy2(data_dir / f"{f}.json", backup / f"{f}.json")
    for f in changed:
        tmp = data_dir / f"{f}.json.tmp"
        tmp.write_text(json.dumps(new[f], indent=1, ensure_ascii=False), encoding="utf-8")
        tmp.replace(data_dir / f"{f}.json")
    log_path = data_dir / "change_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else []
    log.append({"time": stamp, "editor": editor.strip(), "reason": reason.strip(), "files": changed, "backup": f"history/{stamp}"})
    log_path.write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")
    if prolog_path or data_dir.resolve() == DATA_DIR.resolve():
        export(new, **({"path": Path(prolog_path)} if prolog_path else {}))
    return changed
