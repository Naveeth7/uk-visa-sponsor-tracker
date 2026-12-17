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
The sponsor register gives name, town, county, route, rating. It does **not** contain annual CoS, occupation or skill counts. The current evidence.csv is a five-employer secondary-source pilot, transcribed from CheckAll employer pages citing Home Office FOI2025/12841 and FOI2026/10200. It is not the original annex, nor comprehensive. Replace with independently validated primary-source records as they become available. Ingest actual FOI rows after checking their definitions and exact employer names. Never infer zero from absent or suppressed rows.
Columns: organisation,year,metric,route,soc,occupation,count,source. metric is assigned, used, granted or applications (as reported by source); route is Skilled Worker or Skilled Worker / Tier 2; a year range is allowed for a source reporting aggregate periods; leave soc and occupation empty for employer-year totals. For occupation-specific rows include a four-digit SOC code and title. count is an exact published nonnegative number, a lower bound ending in +, or an explicitly published suppression range (1-5 or 0-5). Use an HTTPS citation for every row. Do not reconstruct suppressed counts from totals. Evidence attaches only to a name appearing in exactly one location in this register. Even exact matches are name-based, not verified legal identity. Do not combine different measures. Ranking compares only matching fixed metrics, periods and occupation descriptions: 2024 assignments, reported 2025 applications, or 2021–2025 reported applications for software development. The pilot coverage is incomplete; rankings are not national rankings or sponsorship probabilities.

Potential original disclosures to acquire and validate:
- Home Office FOI 2025/12841, employer CoS assigned 2021–2024: https://www.whatdotheyknow.com/request/request_for_certificate_of_spons_2
- FOI 2026/03501, 2025 CoS used: https://www.whatdotheyknow.com/request/2025_cos_data
- FOI 2026/10200, reported 2021–2025 employer occupation/salary records (original annex not yet acquired).
- Official immigration statistics and register: https://www.gov.uk/government/collections/immigration-statistics-quarterly-release and https://www.gov.uk/government/publications/register-of-licensed-sponsors-workers

Next: verified FOI importers, occupation/annual data charts, career links and vacancy-level evidence, optional TiDB for long-term snapshots and jobs. Technology demand should be derived from current adverts, not assumed from SOC codes. Do not store personal applications or credentials in this public repo.
