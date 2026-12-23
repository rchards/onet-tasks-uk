# Computer tasks from every UK job, done by AI

A UK port of Ethan Mollick's [onet-tasks](https://github.com/emollick/onet-tasks), in which AI agents did 10,643 work assignments drawn from every US job and other agents graded them. This repository carries those results over to the 412 occupations of the UK's Standard Occupational Classification (SOC 2020), with UK employment and pay.

> **No UK work was done or graded here.** Every assignment was written for an invented US employer. The UK figures show what the US results imply if similar jobs involve similar work. [Limits](docs/LIMITS.md)

## Main results

Every worker counts once, and tasks count by importance and relevance, as in the original.

| | US (original) | UK (this port) |
|:---|---:|---:|
| Work that can be done wholly at a computer | 26% | 31% |
| Work partly done at a computer (not tested) | 26% | 28% |
| All work that AI did with no human effort needed, everyday assignments | 15% | 17% |
| The same, demanding assignments | 3.5% | 3.5% |
| The same, everyday assignments after a team of AI reviewers | | 22% |

The UK figure is higher because more of its workers are in professional and office jobs. The graders were AI agents running on the model that did the work. Stricter judges cut the original's US figure of 15% to 12% or 9%, and would cut the UK one in proportion.

| Major group | People | Computer work | Needed no human effort |
|:---|---:|---:|---:|
| Managers, directors and senior officials | 3.8m | 38% | 16% |
| Professional | 9.1m | 43% | 19% |
| Associate professional | 4.9m | 41% | 20% |
| Administrative and secretarial | 3.0m | 51% | 45% |
| Skilled trades | 2.7m | 14% | 7% |
| Caring, leisure and other service | 2.9m | 8% | 3% |
| Sales and customer service | 1.9m | 29% | 21% |
| Process, plant and machine operatives | 1.8m | 11% | 9% |
| Elementary | 3.0m | 7% | 6% |

## What is here

| Path | What it holds |
|:---|:---|
| [`data/uk_jobs.csv`](data/uk_jobs.csv) | One row per UK occupation: people, pay, share of computer work and results. Start here |
| [`data/uk_assignments.csv`](data/uk_assignments.csv) | Each everyday and demanding assignment beside every UK occupation it speaks to, with its result and its folder in the original |
| [`data/crosswalk_uk_us.csv`](data/crosswalk_uk_us.csv) | The 791 links between UK occupations and O\*NET jobs, with weights |
| [`data/summary.json`](data/summary.json) | The national figures above |
| [`data/source/`](data/source) | UK employment, pay and task statements as used |
| [`rerun/`](rerun/README.md) | UK versions of the prompts, to redo the study on ONS's own 2,647 task statements |
| [`docs/METHOD.md`](docs/METHOD.md), [`docs/LIMITS.md`](docs/LIMITS.md) | How it was made and what it cannot tell you |

Column names are explained in [docs/METHOD.md](docs/METHOD.md#columns).

## Rebuild it

```
pip install -r requirements.txt
scripts/fetch_sources.sh     # the original's tables at a fixed version, into sources/
python3 scripts/port.py      # writes data/
python3 tests/test_port.py   # includes the check that US weights give the original's figures
```

## Credit and licence

Results, tasks and prompts: Claude, overseen by Ethan Mollick (The Wharton School, University of Pennsylvania). *Computer tasks from every job, done by AI.* 2026. https://github.com/emollick/onet-tasks. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changed here: matched to UK occupations and reweighted, and two prompts adapted.

UK employment, pay, occupation titles and task statements: Office for National Statistics. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The task statements were taken from the file compiled by [Ransom and Whittle](https://github.com/ransomjc/AI-exposure-and-output-quality-uk) (CC BY 4.0).

This repository includes information from the O\*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under CC BY 4.0. USDOL/ETA has not approved, endorsed or tested these changes. O\*NET® is a trademark of USDOL/ETA.

The tables made here are under CC BY 4.0 and the code under the [MIT licence](LICENSE). This is an independent port. Neither Ethan Mollick nor ONS has reviewed it. Built by Richard Stirling with Claude, December 2026.
