# SCH Antibiogram

Static web page for the SCH cumulative antibiogram: susceptibility by organism and specimen type, resistance badges, broad-spectrum agents, and resistance trends with a 2027 projection.

Open `antibiogram/index.html` from any static host (GitHub Pages, or the same host as `tat.html`). It needs no server code: it reads `data/ast.json` and `data/isolates.json` next to it.

## Files

| Path | What it is |
|---|---|
| `index.html` | The page (three tabs: overview, susceptibility by specimen, resistance forecast) |
| `data/ast.json` | % susceptible and number tested per year × half-year × specimen × organism × agent |
| `data/isolates.json` | Number of isolates per year × half-year × specimen × organism |
| `fonts/` | DM Serif Display (SIL Open Font License 1.1), used for the page title |
| `vendor/d3-7.9.0.min.js` | d3 v7.9.0 (ISC License, see `vendor/d3-LICENSE.txt`) |
| `src/hero3d.jsx`, `vendor/hero3d.min.js` | The 3-D header scene (React Three Fiber), source and bundle; rebuild steps in `vendor/THIRD_PARTY.md` |
| `vendor/liquid-glass/` | Liquid Glass JS (MIT), the glass panel behind the tabs |
| `tools/parse.py`, `tools/build.py` | Rebuild the two data files from the N Health `SCH_Antibiogram_*.xls` exports |
| `apps-script/` | The same page as a Google Apps Script web app (see `apps-script/README.md`); rebuild with `python3 tools/build_appsscript.py` |

## Updating the data

1. Put the `.xls` exports in one folder and add each new file name to `FILES` in `tools/parse.py` with its year and half-year (`H1` = Jan–Jun, `H2` = Jul–Dec). The period comes from the file name, because the dates inside some sheets are wrong.
2. Run `python3 tools/parse.py <xls-folder> rows.json`, then `python3 tools/build.py` (it reads `rows.json` and writes `ast.json` and `isolates.json`).
3. Copy the two JSON files into `data/` and add the new half-year to `PERIODS` and the forecast `HALVES` list in `index.html`.

Data rules: names that differ only in spacing are merged; rows the report lists separately stay separate; the `Unidentified` sheet of Jan–Jun 2026 duplicates `Blood` and is skipped; the `All` sheet is skipped.
