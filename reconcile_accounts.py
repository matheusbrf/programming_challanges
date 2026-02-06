from datetime import datetime
from typing import List, Tuple
from copy import deepcopy


def dates_match(date1: str, date2: str) -> bool:
    d1 = datetime.fromisoformat(date1.strip())
    d2 = datetime.fromisoformat(date2.strip())
    delta = abs((d1 - d2).days)
    return delta <= 1


def transactions_match(trans1: List[str], trans2: List[str]) -> bool:
    return (dates_match(trans1[0], trans2[0]) and
            trans1[1].strip() == trans2[1].strip() and
            trans1[2].strip() == trans2[2].strip() and
            trans1[3].strip() == trans2[3].strip())


def find_best_match(transaction: List[str], candidates: List[Tuple[int, List[str]]]) -> int:

    trans_date = datetime.fromisoformat(transaction[0].strip())
    best_idx = -1
    best_priority = 999

    for idx, (orig_idx, candidate) in enumerate(candidates):
        if transactions_match(transaction, candidate):
            cand_date = datetime.fromisoformat(candidate[0].strip())
            delta = (cand_date - trans_date).days

            if delta == -1:
                priority = 0
            elif delta == 0:
                priority = 1
            elif delta == 1:
                priority = 2
            else:
                continue
                
            if priority < best_priority:
                best_priority = priority
                best_idx = idx
    
    return best_idx


def reconcile_accounts(lista1: List[List[str]], lista2: List[List[str]]) -> Tuple[List[List[str]], List[List[str]]]:

    result1 = deepcopy(lista1)
    result2 = deepcopy(lista2)
    
    matched1 = [False] * len(lista1)
    matched2 = [False] * len(lista2)

    available1 = [(i, trans) for i, trans in enumerate(result1)]
    available2 = [(i, trans) for i, trans in enumerate(result2)]

    # match list1 against list2
    for i, trans1 in enumerate(result1):
        if matched1[i]:
            continue

        # collect unmatched candidates from list2
        candidates = [(idx, trans) for idx, trans in available2 if not matched2[idx]]

        if candidates:
            best_idx = find_best_match(trans1, candidates)

            if best_idx != -1:
                orig_idx = candidates[best_idx][0]
                matched1[i] = True
                matched2[orig_idx] = True

    # match remaining list2 items against list1
    for i, trans2 in enumerate(result2):
        if matched2[i]:
            continue

        candidates = [(idx, trans) for idx, trans in available1 if not matched1[idx]]

        if candidates:
            best_idx = find_best_match(trans2, candidates)

            if best_idx != -1:
                orig_idx = candidates[best_idx][0]
                matched2[i] = True
                matched1[orig_idx] = True

    # append status column: 'FOUND' or 'MISSING'
    for i in range(len(result1)):
        result1[i].append("FOUND" if matched1[i] else "MISSING")
    for i in range(len(result2)):
        result2[i].append("FOUND" if matched2[i] else "MISSING")

    return result1, result2


if __name__ == "__main__":
    a = [
        ["2020-12-04", "Tecnologia", "16.00", "Bitbucket"],
        ["2020-12-04", "Jurídico", "60.00", "LinkSquares"],
        ["2020-12-05", "Tecnologia", "50.00", "AWS"],
    ]
    b = [
        ["2020-12-04", "Tecnologia", "16.00", "Bitbucket"],
        ["2020-12-05", "Tecnologia", "49.99", "AWS"],
        ["2020-12-04", "Jurídico", "60.00", "LinkSquares"],
    ]
    r1, r2 = reconcile_accounts(a, b)
    print("File 1:")
    for row in r1:
        print(",".join(row))
    print("\nFile 2:")
    for row in r2:
        print(",".join(row))