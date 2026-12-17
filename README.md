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

| State | Period | As of | Source | Scope |
|---|---|---|---|---|
| CO | FY2026 (Jul 1 2025 to Jun 30 2026) | Report dated Sep 10 2026 | [ECMC Orphaned Well Program reports](https://ecmc.colorado.gov/regulation/orphaned-well-program/owp-reports), FY2026 annual report pp. 5 to 6 | Field-project spending across whole sites (plugging, monitoring, flowlines, remediation, reclamation); staff mostly excluded.  Spend is the p. 5 figure ($26,524,512); Table 3 on p. 106 prints $4 more. |
| CO | FY2025 (Jul 1 2024 to Jun 30 2025) | Jun 30 2025 | [ECMC Orphaned Well Program reports](https://ecmc.colorado.gov/regulation/orphaned-well-program/owp-reports) | Same whole-site definition. |
| TX | FY2026 (Sep 1 2025 to Aug 31 2026) | Release dated Sep 30 2026 | [RRC news release](https://www.rrc.texas.gov/news/rrc-hits-new-record-in-tackling-orphaned-wells/) | State-managed plugging; site remediation reported separately.  Bay and offshore inclusion unknown. |
| NM | FY2026 (Jul 1 2025 to Jun 30 2026) | Aug 3 2026 | [EMNRD release](https://ladailypost.com/new-mexico-oil-conservation-division-sets-record-for-plugging-orphan-wells/); [official testimony quoted by Source NM](https://sourcenm.com/2026/08/03/new-mexico-plugs-record-number-of-abandoned-oil-and-gas-wells-thanks-to-biden-era-funding/) | Plugging only.  Marked inferred: the spend figure is an official's testimony as quoted in press, not an agency document.  Derived figure is about 5% above OCD's stated $236,000; the gap is unexplained. |
| PA | IIJA Initial Grant | Release dated Oct 25 2024 | [PA DEP news release](https://www.pa.gov/agencies/dep/newsroom/shapiro-administration-plugs-orphan-well-that-contaminated-famil) | Agency-stated per-well figure only; spend and count not published. |
| KS | IIJA Initial Grant (Jan 2023 to Nov 2024) | 2025 report | [KCC 2025 Abandoned Oil and Gas Well Status report](https://www.kcc.ks.gov/images/PDFs/legislative-reports/2025_Abandoned_Oil_Gas_Well_Status.pdf) | Contractor plugging payments. |
| ND | IIJA Initial Grant D22AP00231 (closed 2025) | Final report | [ND DMR final performance report](https://www.dmr.nd.gov/dmr/sites/default/files/documents/IIJA/Compliance/Final_Performance_Report_D22AP00231.pdf) | Plugging, reclamation, and administration priced separately. |
| LA | FY2026 | n/a | [Louisiana Legislative Auditor, Oct 2024](https://app.lla.la.gov/publicreports.nsf/0/fd253aa20b74174d86258bbf00730b5c/$file/summary00006296a.pdf) | No FY2026 figures found.  Most recent primary source covers FY2020 to FY2023 without a spend total. |

### Not included

These were reviewed and left out of the table because they aren't agency program figures for a defined period:

- New Mexico State Land Office enforcement results (operator-paid plugging and an avoided-cost estimate of undefined scope).
- Texas per-well trend from IEEFA (a think tank), the Louisiana figures attributed to LOGA (a trade association), and the Center for Biological Diversity (an advocacy group) coastal well analysis.
- Oklahoma, where the only per-well figure found is from press coverage.

## Independence

This is independent work by Subsurface Risk Analytics.  It doesn't endorse any candidate, policy outcome, or product, and it takes no position on bonding levels or on any class of operator.

## License

MIT, covering the code and the data file.  See `LICENSE`.  The underlying agency figures are public records; cite the original sources listed above.
