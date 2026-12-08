# lock_all.py <in> <out>: заблокировать все дорожки и переходные (для следующего прохода Freerouting по остатку)
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); n = 0
for t in b.GetTracks():
    if not t.IsLocked(): t.SetLocked(True); n += 1
pcbnew.SaveBoard(sys.argv[2], b); print("locked", n)
