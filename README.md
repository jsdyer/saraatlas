# SARA Atlas

Explore Canadian species at risk by name, population, federal status and reported range. [Compare provinces, territories and oceans](https://coolcode.ca/saraatlas/results/regions/). [Open SARA Atlas](https://coolcode.ca/saraatlas/) · [Saved results](https://coolcode.ca/saraatlas/results/)

<!-- coolcode:guide -->
Choose Canada & world to compare a species’ global IUCN category with its Canadian populations. Pick a status bar to see which populations it counts. Try a decade of GBIF records for Canada or another country. These counts reflect reporting effort and cannot tell you how many animals are alive. Pick two named populations under one common name and compare risk, date and range side by side. Try northern and southern resident killer whales. Compare the Acadian, Grey and Olive-sided Flycatchers. Each has a different Canadian assessment. Open the Extinct table to separate entire species such as the Great Auk from lost populations such as the Ungava grizzly. Extirpated wildlife survives outside Canada. Search all seven scientific categories or use the separate federal list for legal status. Check the assessment date and the population named on each row.
<!-- /coolcode:guide -->

## Compare two places

Choose **Compare places** to open [British Columbia and Nova Scotia](https://coolcode.ca/saraatlas/?region=British+Columbia&other=Nova+Scotia&area=both#matches), or start with a selected place and choose a second one. The three counts split matching Schedule 1 entries into those with the first place alone, both places and the second place alone. “Alone” applies within that pair. A population can also occur in other regions. Pick any count to see the entries and their highlighted range names. The comparison uses the same 2025 ranges as the regional chart.

For example, [compare the Pacific and Atlantic oceans](https://coolcode.ca/saraatlas/?region=Pacific+Ocean&other=Atlantic+Ocean&area=both#matches). Look up the Red-necked Phalarope under its scientific name in Schedule 1 and compare its entry with tables 6–9 of the 2025 assessment report. A shared entry requires both places in the very same listed population’s matched range. Two populations sharing a name do not qualify each other. No count can confirm a local sighting.

The three counts reflect keywords, wildlife group and federal status. The status buttons show the breakdown of the active part of the comparison across all statuses. **End comparison** returns to the first place. **Copy link** keeps the filters, active portion and page in a URL. **Download CSV** exports every matching entry across pages, with its original range type, federal edition, check timestamp and source links. All calculations and exports run in the browser.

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

## Canada and the world

In [Canada & world](https://coolcode.ca/saraatlas/results/global/), start with Killer Whale. Five population assessments in COSEWIC’s May 2025 report cover different groups. In December 2023 the committee assessed the Northern Residents as Threatened and Southern Residents as Endangered. Select either bar for the names, dates and ranges. The scale runs from zero to the number of named assessments of that species. Read the separate global category and open the original assessment for its date and scope. A difference between the two scales cannot establish a change over time. The two systems have different categories and geographic units.

The tool groups only named populations with an explicit two-part scientific name in COSEWIC tables 6–9. A search for a population or place identifies species and leaves all their populations available for comparison. For example, try Ungava to find both grizzly bears and belugas. Table 8 has many missing scientific names. The label White Hake follows Parks Canada for the two Urophycis tenuis populations printed as “HakeWhite,” in the COSEWIC report.

- **IUCN Red List**. The [v4 API](https://api.iucnredlist.org/api-docs/index.html) supplies the edition via `information/red_list_version` and the global category via `taxa/scientific_name` with `genus_name` and `species_name`. The adapter requires the identical binomial, species rank, matching taxon ID, exactly one latest assessment and global scope code 1. Ambiguous, regional and missing results stay unmatched. Names can mask changes in taxonomy. The site uses the category for each named taxon and cites the original assessment. See [IUCN’s terms, especially sections 3 and 4](https://www.iucnredlist.org/terms/terms-of-use). Keep this educational use noncommercial. Never archive or redistribute API responses, narratives, population trends or locations. Check with IUCN before extending these uses. The page credits the edition and displays the actual edition-check date.
- **GBIF**. Press Load GBIF chart for a separate, live decade of [CC0](https://creativecommons.org/publicdomain/zero/1.0/) occurrence record counts. Select Canada, worldwide, or another country by ISO two-letter code and set the last year. The browser sends the scientific name to [GBIF species match v2](https://api.gbif.org/v2/species/match?scientificName=Orcinus%20orca). An exact, accepted species supplies the taxonKey for [GBIF occurrence search](https://techdocs.gbif.org/en/openapi/v1/occurrence). The year facet counts only PRESENT, CC0_1_0 records, with country omitted for worldwide searches. Limit zero requests totals without coordinates or individual records. A repeated record can describe the same organism. Differences in recording effort, time to publication and licence coverage affect the counts. An empty year cannot establish absence. The largest count sets the scale. Each bar links to that year’s GBIF search. GBIF requires no key for this lookup. See [GBIF citation guidance](https://www.gbif.org/citation-guidelines) if using records in research.

Search text, selected filters and species can appear in shared links. The GBIF lookup runs only when requested. The site never sends a visitor’s typed search to IUCN. GBIF totals are transient and independent of the weekly capture.

## Expand or customize

Change the opening species and shortcuts in the globalExamples list in web/config.json. Use exact two-part scientific names of named Canadian populations. The full selector comes from the report. The first shortcut opens initially. Changing the source edition or adding a new binomial requires a manual Pages workflow run to check the new names before publishing.

Set `rangeExample` in `web/config.json` to two distinct place names from the current assessed ranges to change the first comparison. The controls derive every place from the data. Check that the comparison opens with shared records, and verify the ocean example against the assessment tables when changing editions.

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

Install `tests/browser-requirements.txt` and Playwright Chromium to run `python3 tests/browser_smoke.py`. Set `CHROMIUM_PATH` to use an installed Chromium. Enable GitHub Pages with **GitHub Actions** as the publishing source. The Pages workflow builds the checked-in capture on pushes to main. Scheduled and manual runs fetch the sources, validate the records, test the site, save the good capture and publish it. The refresh schedule is `43 8 * * 2` UTC. A failed fetch or validation stops publication. The Canadian inputs use no key. Schedule 1 uses [Justice Canada’s XML repository](https://github.com/justicecanada/laws-lois-xml/blob/main/eng/acts/S-15.3.xml). The source consolidation date remains distinct from the weekly check.

For the IUCN step, keep IUCN_REDLIST_TOKEN in this repository’s GitHub Actions secrets only. The scheduled and manual runs on main check the release and query names only when the edition changes or a new scientific name appears. Calls run in sequence with delays. Tests and the offline build use the checked-in category citations without a secret. The builder publishes only the version and time of the last edition check in [global-check.json](https://coolcode.ca/saraatlas/data/global-check.json). The weekly workflow retains its existing guard. To repeat a check, open Actions → Browser tool · Check and publish → Run workflow on main.

## Design credits

The orca and monarch illustration is decorative. Source Serif 4, DM Sans and IBM Plex Mono are served locally. The font licences are in `web/fonts/`.
