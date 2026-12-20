# UK entry-level jobs: industry, occupation and hiring

[Employment results](results.csv) · [Hiring rates](data/hiring.csv) · [Python](analysis.py) · [Source files](../sources.csv)

The estimated number of UK IT professionals grew **10.6%** between 2022 and 2025. Among 16–24-year-olds it fell **19.7%**. Age is not seniority, so I also compared hiring for entry-level and senior roles.

Run `python3 uk-entry-level-jobs/analysis.py` from the repository root to regenerate [results.csv](results.csv) and print the hiring comparisons. Each change in the CSV is relative to 2022, not the preceding year. The three sources answer different questions.

## 1. Which industries had more jobs for young people?

[HMRC payroll tables](https://www.gov.uk/government/statistics/uk-payrolled-employments-by-nationality-region-industry-age-and-sex-from-july-2014-to-december-2025) · [Extract](data/payroll.csv)

From December 2022 to December 2025, 18–24-year-olds held **37,000 more payroll jobs** in accommodation and food services and **36,600 fewer** in information and communication. Tables 12 and 13 give the female and male counts for all nationalities. I added the two counts for each age band and compared the same month each year because the series is not seasonally adjusted.

The all-industry figure is **broadly flat** whichever table you use, but the sign changes:

| HMRC, ages 18–24 | Dec 2022 | Dec 2025 | Change |
| --- | ---: | ---: | ---: |
| Table 2: published age total | 3,762,500 | 3,755,700 | −6,800 (−0.18%) |
| Table 3: female + male, as in the industry breakdowns | 3,754,000 | 3,755,700 | +1,700 (+0.05%) |

The 2022 gap is too large to explain by rounding to the nearest hundred alone. I kept both series separate. These are PAYE jobs, not unique people, vacancies or new hires. They exclude self-employment and cannot tell us who moved between industries.

## 2. Who worked in IT, regardless of industry?

[ONS Annual Population Survey](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/adhocs/3537employmentby3digitoccupationandagegroupuk2021to2025) · [Extract](data/it-professionals.csv)

The annual estimates count people by their main occupation (SOC 2020 code 213, Information Technology Professionals). I used cells C23:G23 in sheets JD22 to JD25. The under-25 share fell from 6.1% to 4.4%, calculated against each year's published total. The youngest band starts at 16, not 18. The ONS cautions about low response rates, so treat the estimates for small groups with care.

## 3. Did entry-level hiring fall faster than senior hiring?

[DSIT, A snapshot of entry-level hiring in the UK](https://www.gov.uk/government/publications/entry-level-hiring-in-the-uk-a-snapshot/a-snapshot-of-entry-level-hiring-in-the-uk) · [Selected figures](data/hiring.csv)

LinkedIn Economic Graph measures for the three months to April 2026 are compared with a year earlier. In engineering, the entry-level hiring rate fell 19% against 10% for senior roles, a gap of −9 percentage points. In legal and sales, senior hiring fell faster.

[The extractor](../extract.py) reads two entry-level occupations from Figure 2 and the entry and senior endpoints for all four functions in Figure 3. Blank senior cells mean that Figure 2 does not report a senior comparison. The data are **changes in hiring rates**, not counts of vacancies or individual hiring probabilities. LinkedIn does not represent the entire UK labour market.

These comparisons cannot isolate the effect of AI. [Raoul Ruparel’s analysis](https://raoulruparel.substack.com/p/key-uk-sectors-are-shedding-young) led me to the sources.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Hiring figures: LinkedIn Economic Graph via DSIT.
