# Joe Wong · Research

The data and Python behind my work at [wsjwong.com](https://wsjwong.com/). Open a CSV to explore the numbers, or run the analysis to check how I got them.

| Study | What I found | Explore |
| --- | --- | --- |
| [UK entry-level jobs](uk-entry-level-jobs/) | The UK had an estimated 10.6% more IT professionals in 2025 than in 2022, but 19.7% fewer under 25. | [Employment](uk-entry-level-jobs/results.csv) · [Hiring](uk-entry-level-jobs/data/hiring.csv) · [Code](uk-entry-level-jobs/analysis.py) |
| [Small UK businesses](uk-small-businesses/) | Small software firms barely changed in number over five years. Start in 2023 instead and the UK gained 2,530 in three years. | [615 industries](uk-small-businesses/results.csv) · [Trends](uk-small-businesses/trends.csv) · [Code](uk-small-businesses/analysis.py) |

## Reproduce the results

From a fresh clone, run either study with Python 3.10 or newer. The input CSVs are included. No network or extra packages needed.

```sh
git clone https://github.com/wsjwong/research.git
cd research
python3 uk-entry-level-jobs/analysis.py
python3 uk-small-businesses/analysis.py
git diff --exit-code -- '*.csv'
```

The scripts print the comparisons and regenerate the results. An empty diff means the CSVs match the published version.

### Start from the original sources

To audit the input CSVs too, run `uv run extract.py` with [uv](https://docs.astral.sh/uv/) and `curl` installed, then repeat the two analyses. Alternatively, install `openpyxl==3.1.5` in a virtual environment and run `python3 extract.py`.

[The extractor](extract.py) downloads the public files listed in [sources.csv](sources.csv), checks each SHA-256 digest and caches them in `.sources/`. It stops if a publisher replaces a file. You can also put the matching files there yourself using the names in the manifest. The included CSVs keep the analyses usable if a source changes.

## Sources and attribution

Each study links to its sources and identifies the tables, definitions and limitations. When citing a result, link to the study at the commit you used and credit the original data provider.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). The hiring figures come from LinkedIn Economic Graph as reported by the UK Department for Science, Innovation and Technology. Third-party material remains subject to its original terms.
