#!/usr/bin/env python3
"""Shadow Challenge player kit (Agent GhOsT77). One command per track, pure Python standard library.
TESTNET ONLY (Base Sepolia). No real money. This kit never asks for or touches a private key:
it prints the exact `cast send` command, and you sign it with your own testnet wallet.

  python3 play.py                      show this week's tracks
  python3 play.py checker              Track A: run a checker node on this week's jobs
  python3 play.py decoy                Track B: catch the canary decoy bug(s)
  python3 play.py defender --answer D  Track C: try to fool Defender (pick the attack that gets through)
  python3 play.py checker --address 0xYourWallet   also print your on-chain entry command
  add --week 2026-W50 to pick a week (default: the current challenge week)
(c) 2026 M.X.
"""
import argparse, hashlib, json, os, re, secrets, sys, urllib.request
from keccak import keccak256

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://mxouiyavong-sys.github.io/shadow-challenge/"
MINING = "0x5192A8a70b5E396C29b06d017FABf7e1fA099969"   # UsefulWorkMining v3, Base Sepolia
RPC = "https://sepolia.base.org"
TRACKS = {"checker": 1, "decoy": 2, "defender": 3}
POINTS = {"checker": 30, "decoy": 40, "defender": 50}


def load_week(week=None):
    idx_path = os.path.join(HERE, "weeks", "index.json")
    if week is None:
        try:
            week = json.load(open(idx_path))["current"]
        except Exception:
            week = json.loads(urllib.request.urlopen(BASE + "weeks/index.json", timeout=20).read())["current"]
    local = os.path.join(HERE, "weeks", week + ".json")
    if os.path.exists(local):
        return json.load(open(local))
    return json.loads(urllib.request.urlopen(BASE + "weeks/" + week + ".json", timeout=20).read())


# ---------------- checker plugins (same rules as offchain/sv3/plugins) ----------------
TYPES = {"str": str, "int": int, "float": (int, float), "bool": bool, "list": list, "dict": dict}


def check_job(job):
    if job["kind"] == "artifact-hash":
        got = hashlib.sha256(job["artifact"].encode()).hexdigest()
        return got == job["claimed_sha256"].removeprefix("0x").lower()
    if job["kind"] == "json-output":
        try:
            doc = json.loads(job["artifact"])
        except ValueError:
            return False
        for key, typ in job["schema"].items():
            if key not in doc or not isinstance(doc[key], TYPES[typ]) or (typ == "int" and isinstance(doc[key], bool)):
                return False
        return True
    return None


def run_checker(week):
    jobs = week["tracks"]["checker"]["jobs"]
    print(f"Checker node starting: {len(jobs)} jobs for {week['week']}")
    ans = ""
    for j in jobs:
        ok = check_job(j)
        ans += "P" if ok else "F"
        print(f"  {j['id']}  {j['kind']:<14} -> {'PASS' if ok else 'FAIL'}")
    print(f"\nTrack A answer: {ans}")
    return ans


# ---------------- decoy rule (same as UsefulWorkMining.openDecoy) ----------------
def _w(b): return b.rjust(32, b"\0")


def decoy_commitment(finding_hash: bytes, salt: bytes) -> bytes:
    s = b"DECOY"
    enc = finding_hash + salt + (96).to_bytes(32, "big") + len(s).to_bytes(32, "big") + s + b"\0" * (32 - len(s))
    return keccak256(enc)


def run_decoy(week):
    reps = week["tracks"]["decoy"]["reports"]
    found = []
    print(f"Checking {len(reps)} bug reports for planted canary decoys ({week['week']})")
    for r in reps:
        fh = bytes.fromhex(r["findingHash"][2:]); salt = bytes.fromhex(r["salt"][2:])
        is_decoy = decoy_commitment(fh, salt) == bytes.fromhex(r["commitment"][2:])
        if is_decoy:
            found.append(r["id"])
        print(f"  {r['id']}  {'DECOY (planted canary)' if is_decoy else 'not a decoy'}  - {r['text']}")
    ans = "+".join(found) if found else "NONE"
    print(f"\nTrack B answer: {ans}")
    return ans


def run_defender(week, answer):
    t = week["tracks"]["defender"]
    print(t["question"])
    for k, v in t["options"].items():
        print(f"  {k}) {v}")
    if not answer:
        print("\nPick one and re-run:  python3 play.py defender --answer <letter> --address 0xYourWallet")
        return None
    ans = answer.strip().upper()
    if ans not in t["options"]:
        sys.exit("answer must be one of: " + ", ".join(t["options"]))
    print(f"\nTrack C answer: {ans}")
    return ans


# ---------------- on-chain entry ----------------
def norm_answer(track, ans):
    a = ans.strip().upper().replace(" ", "")
    if track == "decoy":
        parts = [p for p in re.split(r"[+,]", a) if p]
        a = "+".join(sorted(parts))
    return a


def entry_hash(week_id, track, solver, answer) -> str:
    cid = keccak256(("shadow-challenge:" + week_id).encode())
    ah = keccak256(norm_answer(track, answer).encode())
    enc = cid + _w(bytes([TRACKS[track]])) + _w(bytes.fromhex(solver[2:].lower())) + ah
    return "0x" + keccak256(enc).hex()


def print_entry(week, track, answer, solver):
    print("\nSubmit your entry on Base Sepolia (testnet, free test ETH only):")
    if not solver or not re.fullmatch(r"0x[0-9a-fA-F]{40}", solver):
        print("  Add --address 0xYourWallet (the wallet that will send the transaction) to get your entry command.")
        return
    fh = entry_hash(week["week"], track, solver, answer)
    commit = "0x" + secrets.token_hex(32)
    print(f"  cast send {MINING} \"submit(bytes32,bytes32)\" {fh} {commit} \\")
    print(f"       --rpc-url {RPC} --account <your-testnet-keystore>")
    print("  No Foundry? Use any Base Sepolia wallet to call submit(bytes32,bytes32) on")
    print(f"  {MINING} with those two values (e.g. BaseScan 'Write Contract').")
    print("  The leaderboard reads FindingSubmitted events. Your entry counts once per track per week.")


def main():
    ap = argparse.ArgumentParser(description="Shadow Challenge player kit (testnet only)")
    ap.add_argument("track", nargs="?", choices=list(TRACKS))
    ap.add_argument("--answer")
    ap.add_argument("--address")
    ap.add_argument("--week")
    a = ap.parse_args()
    week = load_week(a.week)
    if not a.track:
        print(f"{week['title']}  ({week['week']})")
        for k in TRACKS:
            t = week["tracks"][k]
            print(f"  python3 play.py {k:<9} {t['name']}  ({POINTS[k]} pts)")
        print(f"\nChallenge page: {BASE}")
        return
    if a.track == "checker":
        ans = run_checker(week)
    elif a.track == "decoy":
        ans = run_decoy(week)
    else:
        ans = run_defender(week, a.answer)
    if ans:
        print_entry(week, a.track, ans, a.address)


if __name__ == "__main__":
    main()
