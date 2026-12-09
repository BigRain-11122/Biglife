# -*- coding: utf-8 -*-
"""smoke_import.py —— 采用层体检（2026-12-09）

跑法：python Tools/agentstack/smoke_import.py
退出码：0 = 一期采用层（mem0）可导入；2 = 有缺件。
"""
import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHECKS = [("mem0", "mem0ai==2.2.1（70,262★ Apache-2.0）")]

def main():
    bad = 0
    for mod, label in CHECKS:
        try:
            m = __import__(mod)
            ver = getattr(m, "__version__", "?")
            print("OK   %-10s %-40s version=%s" % (mod, label, ver))
        except Exception as e:
            bad += 1
            print("MISS %-10s %-40s %s" % (mod, label, e))
    print("SMOKE " + ("PASS" if not bad else "FAIL 缺 %d 件" % bad))
    return 0 if not bad else 2

if __name__ == "__main__":
    sys.exit(main())
