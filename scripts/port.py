"""Carries the results of onet-tasks from US jobs to the 412 occupations of UK SOC 2020.

Writes data/uk_jobs.csv, data/uk_assignments.csv and data/summary.json.
"""
import csv, json, re
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC, DATA = ROOT / "sources", ROOT / "data"

# Names that tie a task to US law, bodies or systems. Finds what the task or its one-line summary says,
# so it is a lower bound: every assignment also has an invented US employer and US place.
US_TERMS = re.compile(
    r"\b(IRS|OSHA|FDA|HIPAA|EPA|FERPA|FMLA|ERISA|SEC|FINRA|FCC|FAA|FEMA|FHA|HUD|USDA|DOT|DEA|CMS|CDC|NLRB|EEOC|ADA|"
    r"IEPs?|CPT|NPDES|TSA|ATF|FBI|DMV|VA|FAFSA|SNAP|TANF|CFR|IBC|NEC|NFPA|ASTM|ANSI|ASHRAE|AASHTO|RCRA|CERCLA|"
    r"Form \d{3,4}\w?|1099|W-[24]|Medicare|Medicaid|Social Security|Title (?:I|II|IV|VII|IX|[1-9]\d?)|Section 8|"
    r"401\(k\)|state law|state board|state agency|state-required|federal|Common Core|"
    r"escrow|zip codes?|Congress|attorney general|grand jury|workers' comp(?:ensation)?|tribal)\b")


def number(s):
    return float(re.sub(r"[^\d.]", "", s)) if isinstance(s, str) else np.nan


def us_results():
    """One row per US job: share of computer work and how the everyday and demanding assignments came out."""
    tasks = pd.read_csv(SRC / "onet_tasks.csv", low_memory=False)
    rate = pd.read_csv(SRC / "typical_lines.csv")[["id", "rt", "im"]]
    tasks = tasks.merge(rate, left_on="onet_task_id", right_on="id", how="left")
    by = tasks.groupby("job_code")
    w = tasks.rt * tasks.im                                      # importance times relevance, as in the original
    w = w.fillna(w.groupby(tasks.job_code).transform("mean")).fillna(1)
    tasks["w"] = w / w.groupby(tasks.job_code).transform("sum")
    cls = tasks.at_a_computer
    J = pd.DataFrame({"computer": (tasks.w * (cls == "yes")).groupby(tasks.job_code).sum(),
                      "mixed": (tasks.w * (cls == "partly")).groupby(tasks.job_code).sum()})
    a = pd.read_csv(SRC / "assignments.csv", low_memory=False)
    a["none"] = (a.no_human_effort_needed == "yes").astype(float)
    f = pd.read_csv(SRC / "factory.csv", low_memory=False)
    # the version that counts: after the last round of AI reviewers it went through, or the first try
    last = f.no_human_effort_needed_after_round_2.fillna(f.no_human_effort_needed_after_round_1)
    f["reviewed"] = (last.fillna(f.no_human_effort_needed_first_try) == "yes").astype(float)
    a = a.merge(f[["onet_task_id", "level", "reviewed"]], on=["onet_task_id", "level"], how="left")
    for level, g in a.groupby("level"):
        g = g.groupby("job_code")
        J[f"{level}_done"] = g.size()
        J[f"{level}_none"] = g.none.mean()
        J[f"{level}_reviewed"] = g.reviewed.mean()
        J[f"{level}_mistakes"] = g.mistakes_that_matter.mean()
        J[f"{level}_hours"] = g.hours_from_scratch.mean()
        J[f"{level}_minutes_left"] = g.minutes_left_for_a_person.mean()
    return J, a


def uk_people():
    """People in employment, UK, July 2025 to June 2026: the sum of the 12 regions Nomis gives."""
    rows = list(csv.reader(open(DATA / "source" / "nomis_aps_jul2025_jun2026.csv", encoding="utf-8")))
    people, hidden = {}, {}
    for r in rows:
        if r and re.match(r"^\d{4} :", r[0]):
            cells = r[1::2]
            people[r[0][:4]] = sum(float(c) for c in cells if re.fullmatch(r"[\d.]+", c))
            hidden[r[0][:4]] = sum(not re.fullmatch(r"[\d.]+", c) for c in cells)
    return pd.DataFrame({"people": people, "regions_hidden": hidden})


def average(link, J, col, weight="weight"):
    """Mean over an occupation's US jobs, leaving out jobs without a value."""
    v = link.onet_code.map(J[col])
    ok = v.notna()
    w = link[weight] * (link.onet_code.map(J.computer) if col.startswith(("everyday", "demanding")) else 1)
    return (v * w)[ok].groupby(link.soc2020[ok]).sum() / w[ok].groupby(link.soc2020[ok]).sum()


def national(share, none, people):
    """Share of all work that is computer work, and share that needed no more from a person."""
    done = share * none.fillna(0)
    return (share * people).sum() / people.sum(), (done * people).sum() / people.sum()


if __name__ == "__main__":
    J, A = us_results()
    link = pd.read_csv(DATA / "crosswalk_uk_us.csv", dtype={"soc2020": str})
    link = link[link.onet_code.isin(J.index)]
    titles = pd.read_csv(DATA / "source" / "soc2020_tasks.csv", dtype=str).drop_duplicates("soc2020_unit")
    U = titles.set_index("soc2020_unit")[["unit_title", "sub_major_title", "major_title"]].apply(lambda s: s.str.strip())
    U.index.name = "soc2020"
    U = U.join(uk_people())
    pay = pd.read_csv(DATA / "source" / "ashe_2026_table14.csv", dtype={"soc2020": str}).set_index("soc2020")
    U["pay_per_hour"], U["pay_per_year"] = pay.median_pay_per_hour, pay.median_pay_per_year
    U["us_jobs"] = link.groupby("soc2020").size()
    U["us_jobs"] = U.us_jobs.fillna(0).astype(int)
    for c in ("computer", "mixed", *[c for c in J.columns if c.startswith(("everyday", "demanding"))]):
        if not c.endswith("_done"):
            U[c] = average(link, J, c)
    U["computer_without_human_effort"] = U.computer * U.everyday_none

    A["us_specific"] = [" ".join(sorted(set(US_TERMS.findall(" ".join(map(str, t)))))) for t in
                        A[["onet_task", "assignment", "summary", "deliverable"]].itertuples(index=False)]
    flag = A.us_specific != ""
    L = link.merge(A[["onet_task_id", "level", "job_code", "onet_task", "assignment", "summary", "kind_of_work",
                      "hours_from_scratch", "minutes_left_for_a_person", "no_human_effort_needed", "mistakes_that_matter",
                      "us_specific", "folder"]], left_on="onet_code", right_on="job_code").drop(columns="job_code")
    L = L.sort_values(["soc2020", "weight", "onet_task_id", "level"], ascending=[True, False, True, True])
    us_tied = (A.us_specific != "").groupby(A.job_code).mean()
    J["us_tied"] = us_tied
    v = link.onet_code.map(us_tied)
    U["us_specific_share"] = (v * link.weight)[v.notna()].groupby(link.soc2020).sum() / link.weight[v.notna()].groupby(link.soc2020).sum()

    out = U.round(4)
    out["people"] = out.people.round().astype(int)
    out.reset_index().to_csv(DATA / "uk_jobs.csv", index=False)
    L.to_csv(DATA / "uk_assignments.csv", index=False)

    jobs = pd.read_csv(SRC / "jobs.csv")
    jobs = jobs[jobs.job_code.isin(J.index)].copy()
    jobs["people"] = jobs.people_employed.map(number)
    jobs["people"] /= jobs.groupby(["job_family", "people_employed", "median_pay"], dropna=False).job_code.transform("size")
    us = jobs.set_index("job_code").people
    covered = U.us_jobs > 0
    K, P = U[covered], U.people[covered]
    res = {"us_check": dict(zip(("computer", "without_human_effort"), national(J.computer, J.everyday_none, us))),
           "uk": dict(zip(("computer", "without_human_effort"), national(K.computer, K.everyday_none, P)))}
    res["uk"]["mixed"] = float((K.mixed * P).sum() / P.sum())
    res["us_check"]["mixed"] = float((J.mixed * us).sum() / us.sum())
    res["uk"]["demanding_without_human_effort"] = national(K.computer, K.demanding_none, P)[1]
    res["uk"]["after_ai_reviewers"] = national(K.computer, K.everyday_reviewed, P)[1]
    res["uk"]["people"] = float(U.people.sum())
    res["uk"]["people_covered"] = float(P.sum() / U.people.sum())
    paid = K.pay_per_hour.notna()
    bill = (P * K.pay_per_hour)[paid]
    res["uk"]["computer_share_of_pay"] = float((K.computer[paid] * bill).sum() / bill.sum())
    res["uk"]["by_major_group"] = [
        [m, int(g.people.sum()), round(float((g.computer * g.people).sum() / g.people.sum()), 3),
         round(float((g.computer_without_human_effort.fillna(0) * g.people).sum() / g.people.sum()), 3)]
        for m, g in K.groupby("major_title", sort=False)]
    e = A[A.level == "everyday"]
    res["us_specific"] = {"share_of_assignments": float(flag.mean()),
                          "everyday_none_flagged": float(e.none[e.us_specific != ""].mean()),
                          "everyday_none_other": float(e.none[e.us_specific == ""].mean()),
                          "uk_weighted_share": float((U.us_specific_share * U.computer * U.people).sum() / (U.computer * U.people)[U.us_specific_share.notna()].sum())}
    (DATA / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
