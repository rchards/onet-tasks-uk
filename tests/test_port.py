"""Run with: python3 tests/test_port.py"""
import json
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data"
x = pd.read_csv(D / "crosswalk_uk_us.csv", dtype={"soc2020": str})
u = pd.read_csv(D / "uk_jobs.csv", dtype={"soc2020": str})
s = json.loads((D / "summary.json").read_text())

assert ((x.groupby("soc2020").weight.sum() - 1).abs() < .001).all(), "weights add up to 1 in every occupation"
assert not x.duplicated(["soc2020", "onet_code"]).any(), "no link twice"
assert len(u) == 412 and u.soc2020.is_unique, "all 412 UK unit groups, once each"
assert set(u.soc2020[u.us_jobs == 0]) == {"1161", "3311"}, "only the armed forces have no US match"
assert u.computer.dropna().between(0, 1).all() and u.everyday_none.dropna().between(0, 1).all()
assert abs(u.people.sum() / 33.3e6 - 1) < .01, "UK employment is about 33.3 million"
# run on US weights, the same code has to give the figures the original study published (whole.json)
assert abs(s["us_check"]["computer"] - .26394) < .0002 and abs(s["us_check"]["without_human_effort"] - .15082) < .0002
print("all checks passed")
