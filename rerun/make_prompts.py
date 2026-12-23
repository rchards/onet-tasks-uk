"""Makes UK versions of the study's first two prompts, ready to run.

  python3 rerun/make_prompts.py sort                      one prompt per UK occupation -> rerun/sort.jsonl
  python3 rerun/make_prompts.py everyday sorted.json      one prompt per computer task -> rerun/everyday.jsonl

sorted.json maps each task_id (such as "2421-T3") to "computer", "part" or "not": the answers to the first step.
Nothing here calls a model. The later steps (doing the work, inspecting, judging) name no country, so the
original prompts and programs serve unchanged: https://github.com/emollick/onet-tasks/tree/main/programs
"""
import json, random, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
PROMPTS = json.loads((ROOT / "sources" / "prompts.json").read_text())
TASKS = pd.read_csv(ROOT / "data" / "source" / "soc2020_tasks.csv", dtype=str)
SOURCE = "the UK's Standard Occupational Classification 2020 (Office for National Statistics)"

UK_RULES = """
# This is UK work

- UK law, regulators, professional bodies, tax, benefits and public services apply, as they stand on the date of the request. Where the four nations differ, follow the one the place is in.
- British English, pounds sterling, day-month-year dates, metric units (miles and pints where people here use them) and A4 paper.
- Use forms, job titles, qualifications and accounting or technical standards that UK employers really use. Do not carry over American ones.
"""

PLACES = [("London", 18), ("Birmingham", 6), ("Manchester", 6), ("Leeds", 5), ("Glasgow", 4), ("Sheffield", 3), ("Bristol", 3),
          ("Liverpool", 3), ("Newcastle upon Tyne", 3), ("Edinburgh", 3), ("Cardiff", 3), ("Nottingham", 2), ("Leicester", 2),
          ("Belfast", 3), ("Coventry", 2), ("Bradford", 2), ("Southampton", 2), ("Portsmouth", 1), ("Hull", 1), ("Stoke-on-Trent", 1),
          ("Derby", 1), ("Plymouth", 1), ("Reading", 2), ("Milton Keynes", 2), ("Swansea", 1), ("Aberdeen", 1), ("Dundee", 1),
          ("Northampton", 1), ("Luton", 1), ("Norwich", 1), ("Ipswich", 1), ("Peterborough", 1), ("Cambridge", 1), ("Oxford", 1),
          ("Exeter", 1), ("York", 1), ("Preston", 1), ("Blackpool", 1), ("Middlesbrough", 1), ("Sunderland", 1), ("Bournemouth", 1),
          ("Brighton", 1), ("Swindon", 1), ("Gloucester", 1), ("Worcester", 1), ("Lincoln", 1), ("Carlisle", 1), ("Inverness", 1),
          ("Derry/Londonderry", 1), ("Newport", 1), ("Wrexham", 1), ("Truro", 1), ("Shrewsbury", 1), ("Hereford", 1), ("Barnsley", 1),
          ("Wigan", 1), ("Grimsby", 1), ("Kettering", 1), ("Bangor, Gwynedd", 1), ("Dumfries", 1)]
SIZES = [("a very small outfit, under 10 people", 2), ("a small organisation, 10 to 50 people", 3),
         ("a mid-sized organisation, 50 to 500 people", 4), ("a large organisation, 500 to 5,000 people", 3),
         ("a very large organisation, over 5,000 people", 2)]
CHANNELS = [("an email from the person's boss", 5), ("an email from a client, customer or outside party", 3),
            ("a short chat message thread", 2), ("a ticket or work order in the organisation's system", 2), ("a memo", 1),
            ("a forwarded email with a note on top", 2), ("notes typed up after a meeting, with this as the action item", 1),
            ("a note left by a colleague who is handing the work over", 1)]
TONES = ["brisk", "friendly and a little scattered", "formal", "plain and specific", "harried, written between meetings",
         "warm", "exacting", "laid-back"]
FIRST = ("Oliver Amelia George Isla Harry Olivia Jack Emily Mohammed Aisha Thomas Sophie James Charlotte David Susan Paul Karen "
         "Andrew Helen Mark Claire Stephen Julie Ian Nicola Gareth Sian Rhys Carys Callum Eilidh Hamish Fiona Conor Aoife Declan "
         "Niamh Imran Fatima Sanjay Priya Rajesh Meera Chidi Ngozi Kwame Abena Tomasz Agnieszka Andrei Elena Wei Mei Yusuf Zainab "
         "Daniel Rebecca Matthew Laura Lee Donna Craig Tracey Simon Joanne Peter Margaret").split()
LAST = ("Smith Jones Taylor Brown Williams Wilson Johnson Davies Patel Robinson Wright Thompson Evans Walker White Roberts Green "
        "Hall Wood Jackson Clarke Khan Ali Hussain Ahmed Begum Singh Kaur Shah Sharma MacDonald Campbell Stewart Fraser Murray "
        "Morrison Hughes Edwards Morgan Lloyd Griffiths Price Kelly Murphy O'Neill Doherty Gallagher Okafor Adeyemi Mensah Boateng "
        "Kowalski Nowak Popescu Chen Li Wong Cooper Turner Hill Ward Baker Harrison Shaw Mitchell Marsh Holt Pickering").split()


def pick(r, pairs):
    return r.choices([p[0] for p in pairs], [p[1] for p in pairs])[0]


def setting(task_id):
    r = random.Random(f"uk-everyday-{task_id}")            # the task's number is the seed, as in the original
    names = [f"{f} {l}" for f, l in zip(r.sample(FIRST, 9), r.sample(LAST, 9))]
    month = r.choice("January February March April May June July August September October November December".split())
    return {"[place]": pick(r, PLACES), "[month and year]": f"{month} 2026", "[size of the employer]": pick(r, SIZES),
            "[how the request arrives]": pick(r, CHANNELS), "[tone]": r.choice(TONES), "[nine names]": ", ".join(names)}


def swap(text, pairs):
    for a, b in pairs.items():
        assert a in text, f"the original prompt has changed: {a!r} is not in it"
        text = text.replace(a, b)
    return text


def sort_prompts():
    p = PROMPTS["01-sort-the-tasks"]
    system = swap(p["texts"]["System prompt"], {"the U.S. O*NET occupational database": SOURCE})
    for code, g in TASKS.groupby("soc2020_unit"):
        text = swap(p["texts"]["Prompt"], {
            "[occupation]: [its description in O*NET]": f"{g.unit_title.iloc[0].strip()} (UK SOC 2020 unit group {code})",
            "1. [task statement]": "\n".join(f"{i}. {t}" for i, t in enumerate(g.task, 1)), "[number]": str(len(g))})
        yield {"id": code, "task_ids": list(g.task_id), "system": system, "prompt": text, "answer_form": p["answer_form"]}


def everyday_prompts(sorted_file):
    cls = json.loads(Path(sorted_file).read_text())
    p = PROMPTS["02-write-an-everyday-assignment"]
    mine = TASKS[TASKS.task_id.map(cls) == "computer"]
    for code, g in mine.groupby("soc2020_unit"):
        for t in g.itertuples():
            others = [o for o in g.task if o != t.task][:12]
            text = swap(p["texts"]["Prompt"], {
                "[occupation]. [its description in O*NET]": f"{t.unit_title.strip()} (UK SOC 2020 unit group {code}).",
                "the U.S. O*NET occupational database": SOURCE, "[the task statement]": t.task,
                "- [the job's other computer tasks, up to twelve]": "\n".join(f"- {o}" for o in others) or "- (none)",
                "tests, AI or O*NET": "tests, AI or occupational classifications",
                "Harlan Creek Dental Group, Boise, ID": "Harlow Mill Dental Practice, Shrewsbury",
                "# What kind of work": UK_RULES.strip() + "\n\n# What kind of work", **setting(t.task_id)})
            yield {"id": t.task_id, "system": p["texts"]["System prompt"], "prompt": text}


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "sort":
        rows = list(sort_prompts())
    elif step == "everyday" and len(sys.argv) == 3:
        rows = list(everyday_prompts(sys.argv[2]))
    else:
        sys.exit(__doc__)
    out = HERE / f"{step}.jsonl"
    out.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    print(len(rows), "prompts ->", out)
