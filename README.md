# Sponsor Signal
A static UK sponsor directory for every employer type, powered by the Home Office register. Uses GitHub Pages and Actions like Council Signal, with Python (standard library) for the data-only pipeline and vanilla JavaScript for private client-side search. No paid services, TiDB or API keys needed for v1.

## Set up
In repository Settings → Pages → Build and deployment → Source, choose **GitHub Actions**. Then Actions → Publish sponsor directory → Run workflow (leave refresh off for the initial 17 December 2026 snapshot). Scheduled weekday runs request the latest official CSV. A failed refresh leaves the previous deployed site unchanged. Pushes rebuild the bundled snapshot: replace the seed with a newer reviewed file when updating evidence; or manually dispatch with refresh enabled.

## Local development
```sh
python -m unittest discover -s scripts
python scripts/build.py
python -m http.server 8000 --directory site
```
Visit http://localhost:8000. Search all licence routes, by employer or trading name contained in the register, town, rating and name-based employer-type hints. Save a private shortlist in browser local storage. Export filtered rows as a CSV. The licence register is a dated snapshot, not a guarantee of visa sponsorship for a role. Similar names are not verified legal entity matches.

## Evidence model and reproducibility

- Licence register: Home Office snapshot dated 17 December 2026, refreshed by scheduled workflow.
- Employer totals: original Home Office FOI 2025/12841 (2021–2024 CoS assigned, Skilled Worker and GBM) and FOI 2026/03501 (2025 CoS used, Skilled Worker/Tier 2 and GBM/ICT). Source disclosures: https://www.whatdotheyknow.com/request/request_for_certificate_of_spons_2 and https://www.whatdotheyknow.com/request/2025_cos_data. Raw original annexes are not included; normalized compressed data preserves suppression and missing values, omitting grand totals. 2025 disclosure only includes published organisations. Missing names/counts are not zero.
- Secondary occupation pilot: data/evidence.csv retains only occupation-specific CheckAll reports for five employers, not verified primary employer/SOC records. Exact unique registered name matching is deliberately conservative and does not establish legal identity. Same-name multiple locations are excluded from evidence joins. Rank only comparable fixed-period/routing/metric counts, never combine assigned with used.
- National occupation and industry data: https://www.gov.uk/government/statistical-data-sets/immigration-system-statistics-data-tables (SOC 2020 workbook, Occ_D02, year ending September 2026). Matched out-of-country main-applicant grants only; excludes unmatched cases and in-country switching. 2026 provisional. Earlier SOC data prior to Q4 2024 modelled; national ranks are not employer-specific.
- ONS skill demand: https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/datasets/skillscompetenciesandotherjobrequirementsfromonlinejobadvertsuk, Table 4, Jan–Sep 2025. Top 15 middle-level skill clusters for each SOC; includes imputed skills; shares of adverts, not sponsorship counts. Statistics in development.

Optional local import steps (requires openpyxl, no dependency for regular site build):

```sh
pip install openpyxl
python scripts/import_foi.py "FOI 2025 12841 J Reddy Annex.xlsx" "Annex B FOI2026 03501.xlsx"
python scripts/import_market.py occupation-soc2020-visas-datasets-sep-2026.xlsx site/market.json
python scripts/import_skills.py skillscompetenciesandotherjobrequirements.xlsx site/skills.json
python scripts/build.py
```

FOI and national statistics are versioned snapshots; scheduled refresh only updates the licence register. Update these datasets separately when newer annexes or official releases become available. Actual vacancy-level sponsorship willingness is not inferred from licensing, historical counts or national skills. No personal applications or credentials should be stored in this public repo.
