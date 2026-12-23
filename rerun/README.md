# Running the study on UK tasks

ONS lists 2,647 tasks for the 412 occupations. `make_prompts.py` fills in UK versions of the original's first two prompts for all of them. **It has not been run against a model.**

| Step | Command or source |
|:---|:---|
| 1. Sort the tasks by computer use | `python3 rerun/make_prompts.py sort` writes one prompt per occupation |
| 2. Write an everyday UK assignment for each computer task | `python3 rerun/make_prompts.py everyday sorted.json` |
| 3. Do the work, estimate hours, inspect, check and judge | The original's prompts 4 to 9 name no country and serve unchanged |

Run `scripts/fetch_sources.sh` first, for the original prompts.

## What was changed

- Tasks come from ONS, not O\*NET.
- 60 UK places, larger ones drawn more often, and a UK mix of names. Each task's number is the seed, as in the original.
- A new section asks for UK law, regulators, tax, standards, spelling, currency, dates and paper.
- The example employer is British.

The demanding assignments (the original's prompt 3) are not adapted yet.

## Before a full run

- **Try it on a small sample.** ONS's task statements are broader than O\*NET's, and there are about six per occupation instead of about twenty. One assignment per task may be too few.
- **Have people in the trade read some of the assignments,** which the original did not do.
- **Budget for it.** The original says nearly every piece of work cost under $10 for the attempt alone. Writing and grading come on top.
- **Compare like with like.** Judges from more than one company would show how much a single model favours its own work.
