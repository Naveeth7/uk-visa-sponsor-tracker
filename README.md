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

## Evidence model
The sponsor register gives name, town, county, route, rating. It does **not** contain annual CoS, occupation or skill counts. The optional data/evidence.csv is intentionally empty until independently sourced data is obtained. Ingest actual FOI rows after checking their definitions and exact employer names. Never infer zero from absent or suppressed rows.
Columns: organisation,year,metric,route,soc,occupation,count,source. metric is assigned, used or granted; route is Skilled Worker; leave soc and occupation empty for employer-year totals. For occupation-specific rows include a four-digit SOC code and title. count is an exact published nonnegative number or 1-5 only when explicitly suppressed in that range. Use an HTTPS citation for every row. Do not reconstruct suppressed counts from totals. Evidence attaches only to a name appearing in exactly one location in this register. Even exact matches are name-based, not verified legal identity. Do not combine different measures. Recent assignment sorting uses the most recent published assignment year for each employer; tech sorting uses published used counts for 213x, 2141, 3131, 3132 as an indicative occupation group, not a skills or sponsorship probability score.

Potential original disclosures to acquire and validate:
- Home Office FOI 2025/12841, employer CoS assigned 2021–2024: https://www.whatdotheyknow.com/request/request_for_certificate_of_spons_2
- FOI 2026/03501, 2025 CoS used: https://www.whatdotheyknow.com/request/2025_cos_data
- FOI 2026/10200, reported 2021–2025 employer occupation/salary records (original annex not yet acquired).
- Official immigration statistics and register: https://www.gov.uk/government/collections/immigration-statistics-quarterly-release and https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers

Next: verified FOI importers, occupation/annual data charts, career links and vacancy-level evidence, optional TiDB for long-term snapshots and jobs. Technology demand should be derived from current adverts, not assumed from SOC codes. Do not store personal applications or credentials in this public repo.
