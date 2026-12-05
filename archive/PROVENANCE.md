# Provenance

`Section2All_xls.xlsx` retrieved on 2026-12-05 by `scripts/fetch.py` from https://apps.bea.gov/national/Release/XLS/Underlying/Section2All_xls.xlsx with the User-Agent `datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)`. Publisher: US Bureau of Economic Analysis (BEA), US Department of Commerce. Stored unchanged; `sources.json` records size, server Last-Modified and sha256 for each fetch.

- Server Last-Modified: Wed, 25 Nov 2026 13:30:11 GMT. sha256 `a72e24ff67513b77fec38fcb1ce947e8b65c9f79d7d9c8fb81c95621ae84b4e3`.
- The workbook holds every NIPA underlying-detail table in Section 2. Sheets used: `U20405-A` (Table 2.4.5U, annual, 1959-2025), `U20405-M` (monthly, 1959M01-2026M10) and `U20406-A` (Table 2.4.6U, chained 2017 dollars, annual, 2007-2025). Each sheet says "Data published November 25, 2026": BEA's release "GDP (Second Estimate) and Corporate Profits, 3rd Quarter 2026" (https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026), issued with Personal Income and Outlays for October 2026.
- The workbook always holds the latest vintage, so re-running `fetch.py` after a later release gives a different file.
- Cross-check: every annual current-dollar value in `data/us-consumer-spending.csv` that has a series in BEA's flat file `NipaDataA.txt` of the same release (24,382 values; archived in github.com/datasets/us-gambling-spending) matches it exactly.

## Licence

From BEA's FAQ "Is permission needed to reproduce information from the BEA web site?", https://www.bea.gov/help/faq/145 (checked 2026-12-05), quoted verbatim:

> Unless stated otherwise, the information posted on the BEA web site is in the public domain and may be used or reproduced without specific permission. A citation such as "Source: U.S. Bureau of Economic Analysis" would be appreciated. Organizations may use the BEA logo on a web page as an aid to establishing link identity, but use of the logo for any other purpose is prohibited.

BEA's citation guidelines (https://www.bea.gov/help/guidelines-for-citing-bea) ask that the vintage of the estimates be identified. No BEA logo is included here.
