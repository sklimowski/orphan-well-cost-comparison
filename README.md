# Orphan well cost comparison

State agencies report what they spend to plug orphaned and abandoned oil and gas wells, and the resulting cost-per-well figures get compared across states.  Those figures often can't be compared directly, because states count spending and wells differently.  Some report plugging cost only.  Others include surface reclamation, remediation, or administration.  Some count wells, others count sites.

This repository holds a sourced table of state figures (`data/state_figures.csv`) and a script that computes the following from each state's own components:

| Measure | Formula | What it shows |
|---|---|---|
| Headline cost per well | reported spend / wells plugged | The figure usually quoted.  Its meaning depends on each agency's spending definition. |
| Plug-only cost per well | plugging spend / wells plugged | Comparable only where the agency separates plugging from other work. |
| Closure cost per site | reclamation or closure spend / sites closed | Site-level cost, where sites are reported. |
| Overhead share | administration spend / total program spend | Where administration is reported separately. |
| Derived vs. stated gap | headline / agency-stated per-well figure, minus 1 | Whether a derived figure reproduces the agency's own. |

A measure is left blank when the source doesn't report the component it needs.  The script never fills a gap.

## Usage

Requires Python 3.13.  No runtime dependencies.

```
pip install -e ".[test]"
owcc data/state_figures.csv -o output/measures.csv
pytest
```

## Data and sources

Each row carries its status: `verified` (read from the cited source), `inferred` (derived or interpreted, with the basis in `notes`), or `no_data`.  Derived sums and ratios computed from verified components are explained in `notes`.

The rows were checked against the source documents on December 17, 2026.  The periods differ, and the per-well figures aren't comparable to each other.

| State | Period | Source | Scope |
|---|---|---|---|
| CO | FY2026 (Jul 1 2025 to Jun 30 2026) | [ECMC FY2026 annual report](https://ecmc.colorado.gov/sites/g/files/lrnvjt1211/files/documents/FY26_Orphaned_Well_Program_Annual_Report_Final.pdf), pp. 4 to 6 | Contractor project spending across whole sites (plugging, monitoring, flowlines, remediation, reclamation).  Staff and overhead appear to be outside it, which is an inference.  ECMC publishes no per-well figure.  Spend is the p. 5 figure ($26,524,512); Table 3 on p. 106 prints $4 more. |
| CO | FY2025 (Jul 1 2024 to Jun 30 2025) | [ECMC Orphaned Well Program reports](https://ecmc.colorado.gov/regulation/orphaned-well-program/owp-reports), FY2025 report p. 5 | Same whole-site definition. |
| TX | FY2026 (Sep 1 2025 to Aug 31 2026) | [RRC news release](https://www.rrc.texas.gov/news/rrc-hits-new-record-in-tackling-orphaned-wells/) and [August 2026 monthly report](https://www.rrc.texas.gov/media/dnxifwtb/august-26-smp.pdf) | Cost of pluggings completed, for wells plugged, invoiced, and approved.  Site remediation, pollution abatement, and staff are outside it. |
| NM | FY2026 (Jul 1 2025 to Jun 30 2026) | [NM OCD legislative presentation](https://www.nmlegis.gov/handouts/RHMC%20110526%20Item%2010%20Orphaned%20Well%20Plugging%20Update.pdf), slides 9 and 18 | State Reclamation Fund and federal grants, contents not defined.  The derived figure ($249,123) differs from OCD's stated $236,000 current average and its $193,000 average for 195 federally funded wells.  OCD's documents don't reconcile them. |
| PA | "In 2024," or since January 2023 | [PA DEP news release](https://www.pa.gov/agencies/dep/newsroom/shapiro-administration-plugs-orphan-well-that-contaminated-famil), Oct 25 2024 | Agency-stated per-well figure only, given with two scopes.  Spend and count not published. |
| KS | Federal initial grant, Jan 16 2023 to Jun 30 2025 | [KCC 2026 status report](https://www.kcc.ks.gov/images/PDFs/legislative-reports/2026%20Abandoned%20Oil%20Gas%20Well%20Status%20Report.pdf) and [project sheet](https://www.kcc.ks.gov/images/PDFs/oil-gas/Federal_Initial_Grant_Public_Review_2025.06.30.pdf) | Payments to plugging contractors for 2,550 wells invoiced. |
| ND | Federal initial grant D22AP00231, to Nov 30 2025 | [ND DMR final performance report](https://www.dmr.nd.gov/dmr/sites/default/files/documents/IIJA/Compliance/Final_Performance_Report_D22AP00231.pdf) | Plugging, reclamation, and administration priced separately. |
| LA | Calendar 2022 and 2023 (reference row) | [Louisiana Legislative Auditor, October 2024](https://app2.lla.state.la.us/publicreports.nsf/0/fd253aa20b74174d86258bbf00730b5c/$file/00006296a.pdf) | Auditor-stated mean for 168 wells in one state program.  Includes pit closure, site remediation, and equipment removal.  No spend total published. |
| OK | Federal initial grant, to Jan 7 2025 (reference row) | [OCC plan, January 2025](https://oklahoma.gov/content/dam/ok/en/occ/documents/og/OCC-Plan-Addressing-Orphaned-Well-Plugging-Challenges.pdf) and Interior Inspector General report 2025-ER-006 | Plugging contracts net of salvage.  Payroll and administration from the Inspector General's report. |

Louisiana and Oklahoma are reference rows.  Neither has a current program-year figure.

`data/article_20_figures_register.csv` lists every figure used in Article 20 of the Subsurface Risk Analytics series on abandoned and orphaned wells, with the page or table for each.  `data/ARTICLE_20_REGISTER.md` explains its columns.  `data/ARTICLE_20_NOTES.md` holds the article's notes on the figures: discrepancies in the sources, scope limits, and choices between versions of a document.

### Not included

These were reviewed and left out of the table because they aren't agency program figures for a defined period:

- New Mexico State Land Office enforcement results (operator-paid plugging and an avoided-cost estimate of undefined scope).
- Texas per-well figure from IEEFA (a think tank), which is a forward estimate for wells not yet plugged.
- Louisiana figures attributed to LOGA (a trade association), and the Center for Biological Diversity (an advocacy group) coastal well analysis.
- Oklahoma per-well figures from press coverage.

## Independence

This is independent work by Subsurface Risk Analytics.  It doesn't endorse any candidate, policy outcome, or product, and it takes no position on bonding levels or on any class of operator.

## License

MIT, covering the code and the data file.  See `LICENSE`.  The underlying agency figures are public records; cite the original sources listed above.
