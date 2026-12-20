# UK jobs: more IT professionals, fewer under 25

The UK had an estimated **10.6% more IT professionals** in 2025 than in 2022, but **19.7% fewer under 25**. The youngest group was the only one that shrank.

| IT professionals by age | 2022 | 2025 | Change |
| --- | ---: | ---: | ---: |
| 16–24 | 76,943 | 61,782 | −19.7% |
| 25–34 | 362,170 | 415,142 | +14.6% |
| 35–49 | 547,527 | 574,818 | +5.0% |
| 50+ | 283,903 | 353,299 | +24.4% |
| **All ages** | **1,270,543** | **1,405,041** | **+10.6%** |

[See the yearly estimates](data/it-professionals.csv) · [Compare employment changes](results.csv) · [Browse hiring rates](data/hiring.csv)

The [ONS Annual Population Survey](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/adhocs/3537employmentby3digitoccupationandagegroupuk2021to2025) counts people by their main job, regardless of their employer’s industry. The share of IT professionals under 25 fell from 6.1% to 4.4%. Treat these as estimates: low response rates make small groups harder to measure.

## Entry-level hiring fell faster than senior hiring in engineering

A 35-year-old can be new to software, and a 24-year-old can have five years’ experience. To compare junior and senior hires directly, I looked at [UK hiring rates on LinkedIn](https://www.gov.uk/government/publications/entry-level-hiring-in-the-uk-a-snapshot/a-snapshot-of-entry-level-hiring-in-the-uk) in the three months to April 2026 against the same period a year earlier.

| Field | Entry level | Senior |
| --- | ---: | ---: |
| Engineering | −19% | −10% |
| Finance | −15% | −13% |
| Legal | −12% | −20% |
| Sales | −6% | −15% |

In engineering, the entry-level rate fell **9 percentage points** more than the senior rate. In law and sales, senior hiring fell faster. These are changes in hiring rates, not counts of vacancies. LinkedIn covers only part of the labour market.

## Gains in hospitality nearly matched losses in information and communication

Between December 2022 and December 2025, 18–24-year-olds held **37,000 more payroll jobs** in accommodation and food services and **36,600 fewer** in information and communication.

The UK total barely changed. [HMRC publishes two breakdowns](https://www.gov.uk/government/statistics/uk-payrolled-employments-by-nationality-region-industry-age-and-sex-from-july-2014-to-december-2025) that give slightly different answers:

| Jobs held by 18–24-year-olds | Dec 2022 | Dec 2025 | Change |
| --- | ---: | ---: | ---: |
| By age (Table 2) | 3,762,500 | 3,755,700 | −0.18% |
| By age and sex (Table 3) | 3,754,000 | 3,755,700 | +0.05% |

One gives a fall of 6,800 jobs and the other a rise of 1,700. The 2022 gap is too large to explain by rounding to the nearest hundred alone, so I kept the two series separate.

[Payroll records](data/payroll.csv) count jobs, not people, and exclude self-employment. They cannot tell us who moved between industries. None of these comparisons isolates the effect of AI.

## How I calculated the figures

- **IT professionals:** I used the ONS occupation code 213, sheets JD22 to JD25, cells C23:G23. Each year’s under-25 share uses that year’s published total. This age group starts at 16, not 18 as in the payroll comparison.
- **Hiring:** The [selected figures](data/hiring.csv) come from LinkedIn Economic Graph via the UK Department for Science, Innovation and Technology. Figure 2 covers entry-level occupations only, so the senior cells are blank for the two occupations shown. Figure 3 compares seniority across four fields.
- **Payroll:** I added the female and male counts for all nationalities in HMRC Tables 3, 12 and 13. I compared Decembers because the figures are not seasonally adjusted. The changes in [the employment results](results.csv) are relative to 2022, not the previous year.

[Raoul Ruparel’s analysis](https://raoulruparel.substack.com/p/key-uk-sectors-are-shedding-young) led me to these sources.

## Reproduce the results

From the [repository root](https://github.com/wsjwong/research#reproduce-the-results), run:

```sh
python3 uk-entry-level-jobs/analysis.py
```

[The analysis](analysis.py) reads the included CSVs, rebuilds [the employment results](results.csv) and prints the hiring comparisons. To start from the original workbooks and charts, see the [source editions](../sources.csv) and [extraction code](../extract.py).

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Hiring figures: LinkedIn Economic Graph via DSIT.
