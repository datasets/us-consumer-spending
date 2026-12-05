# Fact check: us-consumer-spending

Claims (README lede, "What stands out", datapackage description and view descriptions), all for 2025 unless stated, current dollars:

- Gambling (line 226) $214bn, more than lines 213 (admissions: 214 cinema + 215 live + 216 sport) + 217 (museums and libraries) = $130bn. Casinos (227) about three-quarters of gambling.
- In the 16-item leisure chart (data/leisure-spending-2025.csv), only alcohol bought in shops (line 99, $233bn) is larger than gambling.
- Video streaming and rental (224) $59bn, five times cinema (214) $12bn; streaming first exceeded cinema in 2015; cinema 2019 was $14bn and 2025 is below it.
- Live entertainment excl. sports (215): $39bn in 2019, $57bn in 2025.
- Health care (172) share of PCE (line 1): 5% in 1959, 17% in 2025; housing and utilities (152) 18% in 2025.
- Services (150) share: 46% in 1959, overtook goods (2) in 1970, 69% in 2025; goods 31%.
- Total PCE about $21 trillion. About 400 categories (402 lines). Main table about 25,000 rows; monthly about 306,000 rows.
- Hierarchy: parent_line from BEA's indentation; parts sum to parents within rounding.

Recompute (run in the dataset root):

```sh
python3 -c '
import csv
v={(int(r["year"]),int(r["line"])):int(r["million_usd"]) for r in csv.DictReader(open("data/us-consumer-spending.csv"))}
y=2025
print("gambling",v[y,226],"admissions+museums",v[y,213]+v[y,217],"casino share",round(v[y,227]/v[y,226],3))
print("alcohol shops",v[y,99])
print("streaming",v[y,224],"cinema",v[y,214],"ratio",round(v[y,224]/v[y,214],2),"first year ahead",min(t for t in range(2007,2026) if v[t,224]>v[t,214]),"cinema 2019",v[2019,214])
print("live 2019",v[2019,215],"2025",v[y,215])
for t in (1959,2025): print(t,"health",round(100*v[t,172]/v[t,1],2),"housing+util",round(100*v[t,152]/v[t,1],2),"services",round(100*v[t,150]/v[t,1],2),"goods",round(100*v[t,2]/v[t,1],2))
print("services first > goods",min(t for t in range(1959,2026) if v[t,150]>v[t,2]),"PCE",v[y,1])
'
```

Things to check: the 2025 values against BEA's interactive Table 2.4.5U; that parent_line matches the table's indentation (spot-check, e.g. lines 156-159, 223-225, 333-341, 342-368); the licence quote against https://www.bea.gov/help/faq/145; that gambling is net of winnings (BEA NIPA Handbook chapter 5).
