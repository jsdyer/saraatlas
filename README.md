# SARA Atlas

Explore Canadian species at risk by name, population, federal status and reported range. [Compare provinces, territories and oceans](https://coolcode.ca/saraatlas/results/regions/). [Open SARA Atlas](https://coolcode.ca/saraatlas/) · [Saved results](https://coolcode.ca/saraatlas/results/)

<!-- coolcode:guide -->
Pick two named populations under one common name and compare risk, date and range side by side. Try northern and southern resident killer whales. Compare the Acadian, Grey and Olive-sided Flycatchers. Each has a different Canadian assessment. Open the Extinct table to separate entire species such as the Great Auk from lost populations such as the Ungava grizzly. Extirpated wildlife survives outside Canada. Search all seven scientific categories or use the separate federal list for legal status. Check the assessment date and the population named on each row.
<!-- /coolcode:guide -->

## Data and interpretation

The [scientific comparison](https://coolcode.ca/saraatlas/results/assessments/) uses all 1,151 entries in tables 6–9 of COSEWIC’s May 2025 report, including 200 Not at Risk and 62 Data Deficient assessments. It searches names, available scientific names, populations and places. Each assessment has its own date. The report is a selection, so the three [flycatchers](https://coolcode.ca/saraatlas/results/flycatchers/) cannot supply the proportion of all Canadian flycatchers at risk. The historical estimate for the Acadian Flycatcher comes from section 2 of the linked 2011 federal recovery proposal. Parks Canada’s assessment export supplies the Grey Flycatcher’s scientific name in the guide. The interactive table omits the scientific name where the published column repeats a common name.

[Extinct](https://coolcode.ca/saraatlas/results/extinct/) covers the assessed unit worldwide. [Extirpated](https://coolcode.ca/saraatlas/results/extirpated/) covers loss from the wild in Canada with survival elsewhere. Dates of disappearance are approximate or last reports, separate from assessment dates. For table 6 only, CoolCode groups the 25 entries into six species, nine subspecies or local forms and ten explicitly named populations. This editorial grouping follows the names in the report. The four lake stickleback forms share a scientific name. A blank population field alone cannot establish species rank. These counts describe the named edition and do not inventory all historical losses. The guide to [grizzlies](https://coolcode.ca/saraatlas/results/grizzly-bears/) and [Atlantic salmon](https://coolcode.ca/saraatlas/results/atlantic-salmon/) shows how a population can disappear while others survive.

The main search uses Schedule 1, Parks Canada assessment records and COSEWIC’s 2025 national range tables. Each result identifies the edition. Published landing pages contain actual rows and summaries in HTML. The browser reads all four saved status groups and filters them locally. Common-word comparison links group names by spelling. They imply no taxonomic relationship. The reverse link to Schedule 1 checks for the same common name, which may cover a different population. Searches and filters appear in shareable URLs. Opening or sharing a link can send those parameters to the web host. No search terms are sent to source agencies. Choosing an official source link opens the provider website.

- [Species at Risk Act · Schedule 1](https://laws-lois.justice.gc.ca/eng/acts/S-15.3/FullText.html)
- [Parks Canada · COSEWIC assessment export](https://parks.canada.ca/nature/science/especes-species/ewb-bwe/rapprts-reports)
- [DFO aquatic species at risk map](https://www.dfo-mpo.gc.ca/species-especes/sara-lep/map-carte/index-eng.html)

- [COSEWIC 2025 range tables](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/publications/canadian-wildlife-species-risk-2025.html)

The range join requires a unique common name, scientific name and population. Extinct and extirpated assessment tables supply historical ranges only. Unmatched entries remain searchable by their legal fields. The region filter includes the 13 provinces and territories and the oceans represented in matched assessment ranges.

The [regional chart](https://coolcode.ca/saraatlas/results/regions/) counts Schedule 1 entries with a unique non-historical range in the 2025 COSEWIC tables. Pick one wildlife group to rerank the places. Each bar uses the largest count for that selection as its full width. A population spanning several regions contributes to each one. Open a bar or a status count to reproduce it in the search. The all-group chart and saved lists work without JavaScript. Status explanations paraphrase [section 2 of the Act](https://laws-lois.justice.gc.ca/eng/acts/S-15.3/section-2.html).

## Comparing populations

[One name, different risks](https://coolcode.ca/saraatlas/results/populations/) groups the explicitly named populations in COSEWIC tables 6–9 by exact published common name. It includes a group when that name has at least two named populations. Each square represents one assessment. Group sizes cannot tell us the abundance, global risk or trend of a species. The page explains the categories using the report’s definitions. The killer whale example follows its assessment history. The selected names can appear in the URL, browser history and shared links. The calculation needs no extra API or collection job.

## Expand or customize

Edit `populationExamples` in `web/config.json` to change the opening name and shortcuts. The full selector and totals rebuild from the saved assessment edition. Check the opening orca text and status explanations against the report when changing editions. Run the build, tests and publication steps below.

For another comparison, append an object to `web/comparisons.json` with a unique lowercase URL slug, label, title, intro, detail and query. Use q, status, scope or kind in the query. Add an optional note and [label, URL] source pair for context. Run the offline build and open the resulting page under results/. The builder checks for an actual match. To change the named report edition, update the source URL and labels, the table numbers and expected totals in scripts/assessments.py, the reviewed extinct names, the guide text and tests. Run the refresh and publication checks below before publishing. The existing weekly refresh already reads the same report and rejects unexpected tables before replacing the saved capture.

Edit `web/config.json` to add a shortcut to `examples` (label plus q, group, facet or region), a search synonym to `aliases`, a saved search to `pages`, or a source under `inputs`. Keep the status explanations in `meanings` aligned with the law and the status colours in `web/style.css`. Surprise me draws a common name from the full edition. Search accepts terms beyond the examples. A saved search must match a real record before publication. The source adapter in `scripts/refresh.py` defines units and reporting periods. The optional `COOLCODE_SOURCE_CACHE` directory can contain previously downloaded original inputs under the filenames used by the adapter.

## Refresh and publish

Use Python 3.12 and Node 22 or later. Run from the repository root.

```sh
python3 scripts/refresh.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Install `tests/browser-requirements.txt` and Playwright Chromium to run `python3 tests/browser_smoke.py`. Set `CHROMIUM_PATH` to use an installed Chromium. Enable GitHub Pages with **GitHub Actions** as the publishing source. The Pages workflow builds the checked-in capture on pushes to main. Scheduled and manual runs fetch the sources, validate the records, test the site, save the good capture and publish it. The refresh schedule is `43 8 * * 2` UTC. A failed fetch or validation stops publication. No API key is required.
