from collections import defaultdict

AMOUNT_FIELDS = ["taxable", "cgst", "sgst", "igst", "total"]


def _key(rec):
    return (rec["supplier_normalized"], rec["invoice_no_normalized"])


def _split_duplicates(records, source):
    seen, unique, duplicates = {}, [], []
    for rec in records:
        k = _key(rec)
        if k in seen:
            duplicates.append({
                "status": "DUPLICATE", "source": source, "record": rec,
                "reason": f"Same supplier and invoice number as row "
                          f"{seen[k]['row_number']} in the {source}.",
            })
        else:
            seen[k] = rec
            unique.append(rec)
    return unique, duplicates


def reconcile(register: list[dict], statement: list[dict]) -> list[dict]:
    reg, results = _split_duplicates(register, "register")
    stm, dups = _split_duplicates(statement, "statement")
    results += dups

    reg_by_key = {_key(r): r for r in reg}
    stm_by_key = {_key(s): s for s in stm}

    for k, r in reg_by_key.items():
        s = stm_by_key.get(k)
        if s is None:
            results.append(_missing(r, stm, "MISSING_IN_STATEMENT", "register", "statement"))
            continue
        diffs = [f"{f}: register {r[f]} vs statement {s[f]}"
                 for f in AMOUNT_FIELDS if r[f] != s[f]]
        results.append({
            "status": "AMOUNT_MISMATCH" if diffs else "MATCHED",
            "register": r, "statement": s,
            "reason": "; ".join(diffs) if diffs else "All amounts agree.",
        })

    for k, s in stm_by_key.items():
        if k not in reg_by_key:
            results.append(_missing(s, reg, "MISSING_IN_REGISTER", "statement", "register"))
    return results


def _missing(rec, other_side, status, found_in, absent_from):
    same_no = [o for o in other_side
               if o["invoice_no_normalized"] == rec["invoice_no_normalized"]]
    base = {"status": status, "source": found_in, "record": rec,
            "reason": f"Invoice {rec['invoice_no_original']} is in the {found_in} "
                      f"but not in the {absent_from}."}
    if same_no:
        names = ", ".join(o["supplier_original"] for o in same_no)
        base["status"] = "REVIEW_SUPPLIER_NAME"
        base["reason"] += (f" The {absent_from} has the same invoice number under "
                           f"'{names}'. Review before merging; not merged automatically.")
    return base


def summarize(results: list[dict]) -> dict:
    counts = defaultdict(int)
    for r in results:
        counts[r["status"]] += 1
    return dict(counts)