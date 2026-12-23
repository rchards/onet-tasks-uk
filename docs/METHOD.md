# Method

## 1. Linking UK occupations to US jobs

Each of the 412 SOC 2020 unit groups is linked to one or more O\*NET jobs. Suggestions came from four signals:

- the official chain of codes: ONS's SOC 2020 coding index gives an ISCO-08 code for each of 32,142 job titles, the US Bureau of Labor Statistics links ISCO-08 to US SOC 2010, and then SOC 2010 to SOC 2018
- how close ONS's task statements for the occupation are to O\*NET's for the job
- how close the job titles are
- how close the 32,142 indexed job titles are to the US title

Claude then read the nine best suggestions for every occupation, chose between them, and added jobs that were missing. No person has reviewed the choices.

The first choice carries half the weight and the others share the rest. A sole match carries all of it. There are 791 links. The armed forces (1161 and 3311) have none, because O\*NET has no tasks for military jobs.

**Check.** Another published mapping, by Stable Future, was used for comparison only. For the 410 occupations it covers, our first choice is on its list in 97%. That check was not blind: disagreements between it and the automatic suggestions had been read before the final choices were made. The mapping has no stated licence and is not included here.

An automatic match from single UK tasks to single US tasks was also tried. In a sample read by eye, only about half were right, so it was dropped.

## 2. Carrying the results over

For each US job: the share of its work that is computer work, with tasks weighted by O\*NET importance times relevance, and the averages over its assignments. A UK occupation takes the weighted average of its US jobs. For results, a US job also counts by its share of computer work, so a job with little of it has little say.

National figures weight occupations by people in employment. The share of all work that needed no human effort is the share of computer work times the share of everyday assignments that needed none, occupation by occupation, as in the original's `whole.json`.

**Check.** The same code run on US jobs and US employment gives 26.39% computer work and 15.08% needing no human effort. Both match the original's figures.

## 3. UK data

- **People:** Annual Population Survey, July 2025 to June 2026, people in employment by occupation, from Nomis. The UK figure is the sum of the 12 countries and regions. Where the survey hides a small figure, it counts as zero, so small occupations are slightly low. The total is 33.28 million.
- **Pay:** Annual Survey of Hours and Earnings, 2026 provisional, Table 14, all employee jobs. Medians. Hidden figures are left blank.

The pay file is a small extract from two ONS workbooks, 14.5a (hourly) and 14.7a (annual), taken from a [public copy](https://github.com/The-Analyst-Office/uk-occupational-earnings-analysis).

## Columns

`uk_jobs.csv`:

| Column | Meaning |
|:---|:---|
| `soc2020`, `unit_title`, `sub_major_title`, `major_title` | The occupation and the groups it belongs to |
| `people`, `regions_hidden` | People in employment, and in how many of the 12 regions the figure is hidden |
| `pay_per_hour`, `pay_per_year` | Median gross pay in pounds |
| `us_jobs` | Number of O\*NET jobs linked |
| `computer`, `mixed` | Share of the work that is wholly, or partly, computer work |
| `everyday_none` | Share of everyday assignments that needed no human effort |
| `everyday_reviewed` | The same after a round of AI reviewers |
| `everyday_mistakes` | Mistakes that matter, per assignment |
| `everyday_hours`, `everyday_minutes_left` | Hours for a person from scratch, and minutes left after the AI. AI estimates |
| `demanding_…` | The same for the demanding assignments, with up to two rounds of reviewers |
| `computer_without_human_effort` | `computer` times `everyday_none` |
| `us_specific_share` | Share of the linked assignments whose short description names a US law, body or system |

`uk_assignments.csv` repeats an assignment for every UK occupation it is linked to. `weight` is the weight of the link. `folder` is its path in the original repository.
