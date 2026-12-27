In 2025 Americans spent $214 billion on legal gambling after their winnings were paid back: more than on cinema, live shows, spectator sports, museums and libraries put together ($130 billion). Of the leisure spending shown in the first chart, only alcohol bought in shops took more.

This dataset makes comparisons like that possible across almost everything households spend money on. It gives the official US figures for consumer spending broken into about 400 categories, from rent and groceries to streaming, pet care and lottery tickets, every year since 1959 and every month, all measured the same way. Each category records the one it belongs to, so the full tree can be rebuilt: streaming is part of audio-video services, which is part of recreation services, and so on up to the total of $21 trillion. The figures come from the US Bureau of Economic Analysis (BEA).

## What stands out

- **Gambling outspends going out.** Gambling took $214 billion in 2025, against $130 billion for cinema, live entertainment, spectator sports, museums and libraries combined. Casinos took three-quarters of it.
- **Streaming has left cinema behind.** Americans spent $59 billion on video streaming and rental in 2025, five times the $12 billion they spent on cinema tickets. Streaming and rental overtook cinema in 2015, and cinema is still below its 2019 level of $14 billion.
- **Live shows have grown since the pandemic; cinema has shrunk.** Spending on concerts, theatre and other live entertainment rose from $39 billion in 2019 to $57 billion in 2025, about 15% more after inflation. Cinema spending fell by about a third after inflation.
- **Health care's share has more than tripled.** It took 5% of consumer spending in 1959 and 17% in 2025, close to housing and utilities (18%).
- **Services overtook goods in 1970** and now take 69% of consumer spending, up from 46% in 1959.

Figures are in current dollars, not adjusted for inflation; comparisons within a year, such as which of two things is bigger, are unaffected. For change over time, `chained_2017_million_usd` gives inflation-adjusted values from 2007.

## Stories from this data

- [Americans lose more on gambling than they spend on shows, sport, film and museums](https://datahub.io/blog/americans-gambling-losses): In 2025 Americans' gambling losses came to about $630 a head, against $380 for live shows, spectator sport, cinema and museums put together.

## Data

- `data/us-consumer-spending.csv`: the main table, one row per year and category, 1959-2025 (about 25,000 rows). Columns:
  - `year`: calendar year.
  - `line`: the category's line number in BEA's Table 2.4.5U.
  - `category`: BEA's name for the category, for example "Gambling" or "Video streaming and rental".
  - `parent_line`: the line this category is part of. Empty for total consumer spending (line 1) and for the addenda.
  - `level`: depth in the tree, from 0 (all consumer spending) and 1 (goods, services) down to 8.
  - `section`: `main` for the tree (lines 1-368); `addenda` for alternative totals such as spending excluding food and energy (lines 369-402), which are not parts of another line.
  - `series_code`: BEA's code for the series, for example `DGAMRC` for gambling.
  - `million_usd`: spending in millions of current dollars.
  - `chained_2017_million_usd`: spending adjusted for inflation, in millions of 2017 dollars, from 2007 (empty before).
- `data/lines.csv`: the 402 categories once each, with parent, level, series code and first year. Use it to rebuild the tree or to look up a line.
- `data/us-consumer-spending-monthly.csv`: monthly spending from January 1959, seasonally adjusted at an annual rate (a month's spending scaled up to a year), one row per month and line (about 306,000 rows). Join to `lines.csv` on `line` for names.
- `data/leisure-spending-2025.csv`, `data/streaming-vs-cinema.csv` and `data/goods-vs-services.csv`: the tables behind the charts, computed from the main table.

To compare two things, pick their lines in `lines.csv` and read `million_usd` for the same year. Some useful lines: gambling 226 (casinos 227, lotteries 228), cinema 214, live entertainment 215, spectator sports 216, museums and libraries 217, video streaming 224, audio streaming 225, cable and satellite TV 219, recreational books 60, alcohol bought in shops 99, alcohol in bars and restaurants 245, tobacco 141, pet services 231, health care 172, housing 153.

## Method

The figures are BEA's personal consumption expenditures (PCE) by type of product: NIPA Table 2.4.5U for current dollars (annual and monthly) and Table 2.4.6U for chained 2017 dollars, the "U" (underlying detail) versions of Tables 2.4.5 and 2.4.6. They are read from BEA's workbook of Section 2 underlying tables, `Section2All_xls.xlsx`, sheets `U20405-A`, `U20405-M` and `U20406-A`. This snapshot is the release of 25 November 2026, published with the second estimate of GDP for the third quarter of 2026.

BEA shows the hierarchy by indenting each label two spaces per level; each line's parent is the nearest line above it one level up. `scripts/build.py` checks that every parent equals the sum of its parts in every year and month, within rounding (lines labelled "Less:" are subtracted), so a misread indent fails the build. It also checks that each annual figure is the average of the twelve monthly rates. Every annual current-dollar value that BEA also publishes in its NIPA flat file `NipaDataA.txt` (24,382 of the 25,186) was cross-checked against the same release of that file, with no differences. BEA's footnote numbers (references to Table 2.5.5) are removed from the labels.

PCE is BEA's measure of the goods and services bought by or on behalf of households. It includes some spending households don't pay for directly, such as health care paid by employers' insurance and government programmes, the imputed rent homeowners would pay themselves, and the spending of nonprofits that serve households. It excludes buying houses and other assets.

Gambling is measured net of winnings: what players stake minus what is paid back to them. Admissions are what people pay to get in.

## Caveats

- **What counts as consumer spending.** PCE includes health care paid by insurers and government on households' behalf and the imputed rent of owner-occupied homes, and excludes house purchases (see Method). Shares such as health care's are shares of this total.
- **Net, not gross, gambling.** The gambling lines count the amount staked minus prizes paid out, not the total bet. Figures for sports-betting "handle" are amounts bet, so they are much larger and not comparable.
- **No separate sports-betting line.** BEA splits gambling only into casinos, lotteries and pari-mutuel (mainly horse racing) betting.
- **Streaming includes rental.** Line 224 is "Video streaming and rental", so earlier years include disc and video rental as well as streaming.
- **Line numbers can change.** BEA occasionally adds or splits lines in comprehensive revisions. `series_code` is the stable identifier.
- **Some series replace others.** Line 156 (tenant-occupied stationary homes and landlord durables) is split into lines 157 and 158 up to 2001 and given as line 159 from 2002. Some newer lines start after 1959; `first_year` in `lines.csv` shows when.
- **Chained dollars don't add up.** Inflation-adjusted values of the parts do not sum to their parent, and BEA publishes them for this table only from 2007.
- **Revisions.** BEA revises recent years every month and the last few years in each annual update (usually September). Any year can change.
- **Rounding.** BEA rounds each line separately, so parts can differ from their total by a few million dollars.

## Source and licence

U.S. Bureau of Economic Analysis, "Table 2.4.5U. Personal Consumption Expenditures by Type of Product" and "Table 2.4.6U. Real Personal Consumption Expenditures by Type of Product, Chained Dollars", NIPA underlying detail, release of 25 November 2026, retrieved 5 December 2026 from https://apps.bea.gov/national/Release/XLS/Underlying/Section2All_xls.xlsx. Interactive tables: https://apps.bea.gov/iTable/?reqid=19&step=2&isuri=1&categories=underlying

Licence: public domain. BEA says (https://www.bea.gov/help/faq/145): "Unless stated otherwise, the information posted on the BEA web site is in the public domain and may be used or reproduced without specific permission. A citation such as "Source: U.S. Bureau of Economic Analysis" would be appreciated. Organizations may use the BEA logo on a web page as an aid to establishing link identity, but use of the logo for any other purpose is prohibited." Source: U.S. Bureau of Economic Analysis.

Related: [US Spending on Gambling and Entertainment](https://datahub.io/core/us-gambling-spending) covers the gambling and admissions lines from this table, with gambling back to 1929.

## Upkeep

Updated monthly. A GitHub Actions job runs on the 3rd of each month, after BEA's monthly Personal Income and Outlays release: it downloads the latest workbook, rebuilds the data and commits if anything changed. The build fails, publishing nothing, if the table changes shape or a parent stops matching its parts. The numbers quoted in this README and in the chart descriptions are for 2025 from the November 2026 release; they are checked by hand once a year.
