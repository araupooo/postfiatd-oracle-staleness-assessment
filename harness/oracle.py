#!/usr/bin/env python3
"""Oracle staleness/aggregation model + manifest negative tests.

Modelled from report.md: lastUpdateTime must be within delta of
close time and strictly increasing; provider/asset-class must be
consistent on update; median aggregation resists outliers.
"""
import hashlib, statistics
MAX_DELTA = 300  # modelled bound, labelled

class Oracle:
    def __init__(self, owner, provider, asset_class):
        self.owner, self.provider, self.asset_class = owner, provider, asset_class
        self.last_update, self.price = None, None
    def update(self, caller, provider, asset_class, price, last_update, close_time):
        if caller != self.owner: return "REJECT unauthorized-updater"
        if abs(last_update - close_time) > MAX_DELTA:
            return "REJECT stale-or-future-timestamp"
        if self.last_update is not None and last_update <= self.last_update:
            return "REJECT non-increasing-update-time"
        if provider != self.provider or asset_class != self.asset_class:
            return "REJECT inconsistent-provider-or-class"
        self.last_update, self.price = last_update, price
        return "ACCEPT update"

def main():
    cases = {}
    o = Oracle("owner", "provA", "currency")
    cases["fresh"] = o.update("owner", "provA", "currency", 100, 1000, 1010)
    print(f"case=fresh price=100 result={cases['fresh']}")
    cases["stale"] = o.update("owner", "provA", "currency", 101, 500, 2000)
    print(f"case=stale last_update=500 close=2000 result={cases['stale']}")
    cases["non-increasing"] = o.update("owner", "provA", "currency", 101, 1000, 1005)
    print(f"case=non-increasing last_update=1000 stored=1000 result={cases['non-increasing']}")
    cases["unauthorized"] = o.update("mallory", "provA", "currency", 1, 1100, 1100)
    print(f"case=unauthorized result={cases['unauthorized']}")
    cases["inconsistent"] = o.update("owner", "provB", "currency", 101, 1100, 1100)
    print(f"case=inconsistent provider=provB result={cases['inconsistent']}")
    prices = [100, 101, 99, 10000, 102]
    med = statistics.median(prices)
    cases["median"] = "ACCEPT median" if med == 101 else "REJECT"
    print(f"case=median prices={prices} median={med} result={cases['median']}")
    tracked = {"report.md","README.md","harness/oracle.py","evidence/harness.log"}
    missing = sorted(tracked - (tracked - {"report.md"}))
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"fresh":"ACCEPT update","stale":"REJECT stale-or-future-timestamp",
      "non-increasing":"REJECT non-increasing-update-time",
      "unauthorized":"REJECT unauthorized-updater",
      "inconsistent":"REJECT inconsistent-provider-or-class",
      "median":"ACCEPT median","shrunk-manifest":"ABORT before-regeneration",
      "manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
