# Article 20 figures register

`article_20_figures_register.csv` lists the figures used in "Cost per Well: What the numerator and the denominator count," Article 20 in the Subsurface Risk Analytics series on abandoned and orphaned wells.  It has 47 rows.  Each row is one figure, or one group of figures from the same page, with its source and the page or table where it appears.

The register was checked against the source documents on December 17, 2026.  Agencies revise and repost these reports, so read the source before relying on a row.

## Columns

| Column | Contents |
|---|---|
| `id` | Row label.  The prefix is the state, `US` for the Interior Department, or `NAT` for national sources. |
| `jurisdiction` | The agency or author.  Think tanks are labeled as such. |
| `figure` | What the row measures. |
| `value` | The figure as the source prints it, with any ratio computed from it. |
| `period_or_as_of` | The fiscal year, grant period, or as-of date. |
| `numerator` | What the dollars cover, where the source says. |
| `denominator` | What is counted. |
| `stated_or_derived` | "Stated" means the source prints the figure.  "Derived" means it was computed here from stated inputs and the agency doesn't publish it.  "Inferred" means a reading of the source that the source doesn't state outright. |
| `source` | The document. |
| `locator` | Page, table, slide, or sheet. |
| `verification` | How the row was checked. |
| `notes` | Discrepancies in the source, scope limits, and related figures. |

## Reading the rows

Fiscal years differ.  Texas runs September to August.  Colorado and New Mexico run July to June.  The Kansas, North Dakota, and Oklahoma rows are grant-to-date.

The per-well figures aren't comparable to each other, which is the subject of the article.  Rows are grouped by jurisdiction and aren't ranked.

Dollar amounts are nominal except Raimi and coauthors (2021), which are in 2019 dollars.

The article's notes on the figures are in `ARTICLE_20_NOTES.md`.

## Independence

This is independent work by Subsurface Risk Analytics.  It doesn't endorse any candidate, policy outcome, or product, and it takes no position on bonding levels or on any class of operator.

## License

MIT, covering this file and the register.  The underlying agency figures are public records.  Cite the original sources.
