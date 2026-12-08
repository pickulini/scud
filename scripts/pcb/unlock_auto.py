# unlock_auto.py <in> <ref_with_hand_locked> <out> [rmx0 rmy0 rmx1 rmy1 ...]: снять блокировку со всех дорожек,
# кроме ручных (заблокированных в опорной плате); удалить переходные/дорожки, попавшие в запретные зоны (по списку DRC).
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); ref = pcbnew.LoadBoard(sys.argv[2]); out = sys.argv[3]
def key(t):
    if t.GetClass() == "PCB_VIA": return ("V", t.GetNetname(), t.GetPosition().x // 1000, t.GetPosition().y // 1000)
    a, c = sorted([(t.GetStart().x // 1000, t.GetStart().y // 1000), (t.GetEnd().x // 1000, t.GetEnd().y // 1000)])
    return ("T", t.GetNetname(), t.GetLayer(), a, c)
hand = set(key(t) for t in ref.GetTracks() if t.IsLocked())
u = 0
for t in b.GetTracks():
    if key(t) not in hand and t.IsLocked(): t.SetLocked(False); u += 1
# удалить элементы из DRC items_not_allowed (json в argv[4], если задан)
rm = 0
if len(sys.argv) > 4:
    d = json.load(open(sys.argv[4])); pts = []
    for v in d["violations"]:
        if v["type"] == "items_not_allowed":
            for i in v["items"]: pts.append((i["pos"]["x"], i["pos"]["y"]))
    for t in list(b.GetTracks()):
        for (x, y) in pts:
            p = t.GetPosition() if t.GetClass() == "PCB_VIA" else None
            cand = [t.GetStart(), t.GetEnd()] if p is None else [p]
            if any(abs(pcbnew.ToMM(c.x) - x) < 0.02 and abs(pcbnew.ToMM(c.y) - y) < 0.02 for c in cand) and key(t) not in hand:
                b.Remove(t); rm += 1; break
pcbnew.SaveBoard(out, b); print("unlocked", u, "removed", rm)
