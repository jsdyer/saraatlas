# SARA Atlas

Search the federal list of species at risk by common name, scientific name, population, taxon and legal status. [Open SARA Atlas](https://coolcode.ca/saraatlas/) · [Saved results](https://coolcode.ca/saraatlas/results/)

<!-- coolcode:guide -->
Each entry preserves the population or subspecies named in the Act. A COSEWIC assessment is shown only for a unique scientific-name and common-name/population match in the Parks Canada export. Federal legal status and the scientific assessment have separate fields.
<!-- /coolcode:guide -->

## Data and interpretation

Schedule 1 of the Species at Risk Act and matched Parks Canada assessment records. Each result identifies the edition. Published landing pages contain actual rows and summaries in HTML. The browser downloads the selected group and filters it locally. No search terms are sent to providers. Choosing an official source link opens the provider website.

- [Species at Risk Act · Schedule 1](https://laws-lois.justice.gc.ca/eng/acts/S-15.3/FullText.html)
- [Parks Canada · COSEWIC assessment export](https://parks.canada.ca/nature/science/especes-species/ewb-bwe/rapprts-reports)
- [DFO aquatic species at risk map](https://www.dfo-mpo.gc.ca/species-especes/sara-lep/map-carte/index-eng.html)

## Expand or customize

Edit `web/config.json` to set the default group, add a saved search to `pages`, or update a source under `inputs`. Search accepts terms beyond the examples. A saved search must match a real record before publication. The source adapter in `scripts/refresh.py` defines units and reporting periods. The optional `COOLCODE_SOURCE_CACHE` directory can contain previously downloaded original inputs under the filenames used by the adapter.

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
