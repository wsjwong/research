# Small UK businesses: software, consulting and hairdressing

[Read the article](https://wsjwong.com/posts/2026/one-person-company-ai/) · [Browse 615 industries](results.csv) · [Yearly totals](trends.csv) · [Python](analysis.py)

The UK had **29,815** small software firms in March 2021 and **29,820** in March 2026. The difference of five is too small to distinguish from rounding. In between, the number fell to **27,290** in 2023.

| Change in firms with 0–4 people | March 2021–26 | March 2023–26 |
| --- | ---: | ---: |
| Hairdressing and beauty | +8,200 | +4,490 |
| Software | +5 | +2,530 |
| IT and management consulting | −45,475 | −655 |

The two largest five-year falls by number of small businesses were in IT consulting and management consulting. Of their combined decline, 29,335 (64.5%) came in the first year, before ChatGPT launched in November 2022. The timing alone cannot establish an AI effect.

## Reproduce or extend the comparison

Run `python3 uk-small-businesses/analysis.py` from the repository root. To compare a different industry, filter [the source extract](data/enterprises.csv) by its four-digit SIC code. Import `sic` as text in spreadsheets to preserve leading zeros.

- [enterprises.csv](data/enterprises.csv) has one row for every March from 2019 to 2026 and each of 615 SIC 2007 classes. The seven size bands are separate counts, not cumulative totals.
- [results.csv](results.csv) ranks industries by the net change in small firms from March 2021 to March 2026, largest fall first. `small` is 0–4 people; `larger` sums all six bands from 5 upwards. A blank percentage means the published starting count was zero.
- [trends.csv](trends.csv) keeps the earlier years so the first annual software change, for March 2020, has a baseline. Software combines programming (6201), publishing of computer games (5821) and other software publishing (5829). Consulting combines 6202 and 7022. Hair and beauty is 9602.

## Source and limits

Office for National Statistics, [UK business: activity, size and location](https://www.ons.gov.uk/businessindustryandtrade/business/activitysizeandlocation/datasets/ukbusinessactivitysizeandlocation), Table 4, columns A–H of the 2019–2026 workbooks. [Source editions](../sources.csv) · [Extraction code](../extract.py).

These are VAT- and/or PAYE-registered enterprises, not local branches, individual workers or necessarily solo founders. Counts are rounded to multiples of five. The ONS [changed how it groups businesses by industry](https://www.ons.gov.uk/businessindustryandtrade/business/activitysizeandlocation/bulletins/ukbusinessactivitysizeandlocation/2026#data-sources-and-quality) in late 2025. Some changes may reflect reclassification. The figures cannot track people changing careers.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
