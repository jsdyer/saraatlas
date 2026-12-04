# SARA Atlas

Explore Canadian species at risk by name, population, federal status and reported range. [Compare provinces, territories and oceans](https://coolcode.ca/saraatlas/results/regions/). [Open SARA Atlas](https://coolcode.ca/saraatlas/) · [Saved results](https://coolcode.ca/saraatlas/results/)

<!-- coolcode:guide -->
Try the killer whale example. Canada lists populations separately, so one common name can have more than one federal status. Select a status for its entries, or try Surprise me for another name. The region chart counts each entry once per matching place. Historical and unmatched ranges remain available in the national list. A scientific assessment can differ from the status in Schedule 1 of the Species at Risk Act.
<!-- /coolcode:guide -->

## Data and interpretation

Schedule 1, Parks Canada assessment records and COSEWIC’s 2025 national range tables. Each result identifies the edition. Published landing pages contain actual rows and summaries in HTML. The browser reads all four saved status groups and filters them locally. Searches and filters appear in shareable URLs. Opening or sharing a link can send those parameters to the web host. No search terms are sent to source agencies. Choosing an official source link opens the provider website.

- [Species at Risk Act · Schedule 1](https://laws-lois.justice.gc.ca/eng/acts/S-15.3/FullText.html)
- [Parks Canada · COSEWIC assessment export](https://parks.canada.ca/nature/science/especes-species/ewb-bwe/rapprts-reports)
- [DFO aquatic species at risk map](https://www.dfo-mpo.gc.ca/species-especes/sara-lep/map-carte/index-eng.html)

- [COSEWIC 2025 range tables](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/publications/canadian-wildlife-species-risk-2025.html)

The range join requires a unique common name, scientific name and population. Extinct and extirpated assessment tables supply historical ranges only. Unmatched entries remain searchable by their legal fields. The region filter includes the 13 provinces and territories and the oceans represented in matched assessment ranges.

The [regional chart](https://coolcode.ca/saraatlas/results/regions/) counts Schedule 1 entries with a unique non-historical range in the 2025 COSEWIC tables. Pick one wildlife group to rerank the places. Each bar uses the largest count for that selection as its full width. A population spanning several regions contributes to each one. Open a bar or a status count to reproduce it in the search. The all-group chart and saved lists work without JavaScript. Status explanations paraphrase [section 2 of the Act](https://laws-lois.justice.gc.ca/eng/acts/S-15.3/section-2.html).

## Expand or customize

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
