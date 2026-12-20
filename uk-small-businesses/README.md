# Small UK businesses: software, consulting and hairdressing

The UK gained **8,200 small hair and beauty businesses** between March 2021 and March 2026. The number of small software firms barely changed. But start in 2023 and a different picture emerges.

| Firms with 0–4 people | Change 2021–26 | Change 2023–26 |
| --- | ---: | ---: |
| Hairdressing and beauty | +8,200 | +4,490 |
| Software | +5 | +2,530 |
| IT and management consulting | −45,475 | −655 |

[Browse all 615 industries](results.csv) · [See the yearly totals](trends.csv) · [Read the article](https://wsjwong.com/posts/2026/one-person-company-ai/)

**Software.** The count fell from 29,815 in March 2021 to 27,290 in March 2023, then recovered to 29,820 in March 2026. The five-year difference of five is too small to distinguish from rounding.

**Consulting.** IT and management consulting saw the two biggest falls across all 615 industries. Of their combined decline, 29,335 (64.5%) came in the first year, before ChatGPT launched in November 2022. The timing alone cannot establish an AI effect.

## Find your industry

Open the [industry comparison](results.csv) and search for a name, such as `hairdressing`, or a four-digit industry code, such as `6201` for programming. The largest falls in small firms come first. The last three columns cover firms with five or more people. A blank percentage means the starting count was zero.

For a different date range, open [the annual counts by business size](data/enterprises.csv). Each row covers one industry in March of one year, from 2019 to 2026. The seven size bands are separate counts. In a spreadsheet, import the `sic` column as text to keep leading zeros.

The table above groups programming (6201), game publishing (5821) and other software publishing (5829) as software. Consulting combines 6202 and 7022. Hair and beauty is 9602.

## Source and limits

Office for National Statistics, [UK business: activity, size and location](https://www.ons.gov.uk/businessindustryandtrade/business/activitysizeandlocation/datasets/ukbusinessactivitysizeandlocation), Table 4, columns A–H of the 2019–2026 workbooks.

These are VAT- and/or PAYE-registered enterprises, not local branches, individual workers or necessarily solo founders. Counts are rounded to multiples of five. The ONS [changed how it groups businesses by industry](https://www.ons.gov.uk/businessindustryandtrade/business/activitysizeandlocation/bulletins/ukbusinessactivitysizeandlocation/2026#data-sources-and-quality) in late 2025. Some changes may reflect reclassification. The figures cannot track people changing careers.

## Reproduce the results

From the [repository root](https://github.com/wsjwong/research#reproduce-the-results), run:

```sh
python3 uk-small-businesses/analysis.py
```

[The analysis](analysis.py) reads the included CSV and rebuilds [the industry comparison](results.csv) and [yearly totals](trends.csv). The trends start in 2019 to give the first annual change in 2020 a baseline. To start from the original workbooks, see the [source editions](../sources.csv) and [extraction code](../extract.py).

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
