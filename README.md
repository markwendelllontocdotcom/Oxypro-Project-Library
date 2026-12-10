# Oxypro Project Library

One shared library of Oxypro Electromechanical's projects: project details and photos, presentation sheets, QA/QC (the Project Quality Plan hand-off to PQP Maker and each project's Method Statement Log) and HSE (the hand-off to HSE Plan Maker).

**Use the app:** [Oxypro Project Library on Claude](https://claude.ai/artifact/T3U712ufURSuMQTfsGDkMy) (shared as "Anyone with the link")
**Version:** 1.19.1 (25 Nov 2026)
**Developed by** Mark Lontoc | Dubai, United Arab Emirates | © 2026 MLWorks. All rights reserved.

This repository holds the source code and the GitHub edition website. The app runs as a Claude artifact: its project list, photos and MSRA Logs live in the artifact's shared database and storage.

The Claude edition also has QA/QC > Pre-Qualification (PQ), which opens the PQ Generator inside the Library. The PQ Generator page and the company documents it uses are kept in Claude only and are not part of this repository or the GitHub edition.

## GitHub edition

`docs/` is the same Library as a plain website that runs without Claude, for GitHub Pages:

- The projects, photos and company logos are a copy of the library as of 2 Nov 2026 (`github/snapshot.json`, `docs/photos/`, `docs/logos/`). Contract values are left out of this public copy (`build.py` blanks them). They are read-only here: no Add, Import, Edit or photo upload. Changes are made in the Claude library and copied here with a new snapshot.
- Presentations (PDF, PowerPoint), Export to Excel, QA/QC (PQP details and file, the MSRA Log) and HSE all work. MSRA Logs are saved in the visitor's browser on that device; Save as gives the Excel or PDF to keep or share. Print opens the PDF in a new tab.
- `src/github/runtime.js` stands in for Claude's runtime (`window.claude`); the page code is the same as the Claude edition.

**Online with GitHub Pages:** `https://markwendelllontocdotcom.github.io/Oxypro-Project-Library/`. Pages publishes `main` from the repository root, where `index.html` opens `docs/` (the Library); with the folder set to `/docs` the same address opens the Library directly. GitHub Pages needs a public repository on a free account (a paid plan for a private one). The website itself can be opened by anyone who has its address.

**To refresh the copy:** read the live projects, add new photos to `github/photos/<asset id>.jpg`, update `github/snapshot.json`, run `python3 build.py` and push.

## What it does

- **Projects:** search and filter by emirate, status and sector. Each project shows its details from the Projects Master List and up to five photos.
- **Presentations:** select one or more projects for a top sheet (four designs), an Oxypro Project Presentation Sheet per project, a summary page and a references page, as PDF or PowerPoint. View / Present runs them full screen first.
- **References page:** the last page of every presentation, a grid of the logos of the Main Contractors, Consultants (lead and MEP) and Clients we worked for (Oxypro itself left out). The companies come from the whole library or only the presentation's projects. Background: off, a faded pattern (the default) or any library project photo, faded (very faint, faint or stronger). Untick a logo to leave it out, add a logo from the device for that presentation, show companies without a logo as names and change the title. More logos go on to a second page (continued). It can be left out of the presentation.
- **QA/QC:** a menu on each project with **PQP details and file**, the **MSRA Log**, the **WIR Log**, the **MIR Log**, the **NCR Log**, the **SOR Log** and **Generate MSRA**.
- **WIR Log and MIR Log** (1.18.0): each project's Work Inspection Request and Material Inspection Request logs, made the way the MSRA Log is. On the page: Summary, seven discipline logs (MEC, PLU, ELE, ELV, FF, LPG, MEP; long logs 50 rows at a time) and the Transmittal Sheet of a chosen day. Reference numbers follow on by discipline (`OXY-WIR-MEP-{DISC}-{NNNN}`, editable). **Save as Excel** gives the Oxypro standard workbook itself with the log filled in (`build/rlog/wir.xlsx`, `mir.xlsx`, prepared from the standard files by `tools/prep_rlog.py`): every sheet, format, formula, list and print setting, with the hidden sheets (Instructions, the Transmittal Sheet's helper sheet, MS Master List). The standard workbooks travel beside the page as `rlog-wir.js` and `rlog-mir.js` and are loaded only when a file is made. Rows are stored in parts (`wirlogparts`, `mirlogparts`), the head in `wirlogs` / `mirlogs`.
- **Library fallbacks** (1.23.1, 10 Dec 2026): `loadScript` tries cdnjs, then the same file and version on jsDelivr, then unpkg (`libMirrors`), for pptxgenjs, jsPDF, SheetJS, ExcelJS, jsPDF-AutoTable and JSZip.
- **Consultant = MEP consultant, optional LEAD CONSULTANT row** (1.23.0, 10 Dec 2026): CONSULTANT in every log's block is the MEP consultant, else the lead consultant (`msDefaultBlock`), and the consultant logo follows (`msLogoNames`). `+ Lead Consultant row` in Edit adds LEAD CONSULTANT under it (`log.lead` in the WIR / MIR / NCR / SOR logs, written to rows 2 to 6 of the workbook; a block row in the MSRA Log). Logs saved earlier: where the consultant was still the library's lead consultant and the project has a different MEP consultant, the name is replaced once (`msConsultantFix`; `cv: 2` / `bv: 3`).
- **Four block rows in every log** (1.22.0, 10 Dec 2026): CLIENT, CONSULTANT, MAIN CONTRACTOR, MEP CONTRACTOR. The MEP CONSULTANT row is out of the MSRA, WIR, NCR and SOR logs too (`RL_BLOCK`; `block4` in `tools/prep_rlog.py` moves the labels up in the templates; an MSRA Log saved earlier loses the row once when opened, marked `bv: 2`).
- **MIR Log format of 10 Dec 2026** (1.21.0): from the user's sample `02. Templates/Template - MIR Log/MIR Log - Template.xlsx`. Columns A to M: SN, Discipline, Reference No., Rev. No., Material Description, LPO/PO No., Delivery Note No., Submitted Date, Returned Date, Review Period, Status, Final Status, Remark (no Planned Submission Date). Four block rows (no MEP CONSULTANT), a logo box each for Client (E), Consultant (F:G), Main Contractor (H:I) and Subcontractor (J:K), the project number in front of the project bar of the log sheets, 200 rows ready. Rows saved earlier keep their old fields in storage; the MIR log no longer shows them.
- **NCR Log and SOR Log** (1.20.0): each project's Non Conformance Report and Site Observation Report logs, the same way. Eight discipline logs (the seven plus HSE), statuses OPEN / CLOSED / RESUBMIT / UR, Received Date, Target Close-out Date (Received Date plus the allowance days, 14 unless changed), Close-out Date, elapsed days and the consultant's response. The Summary gives Total Raised, the four statuses, Overdue, Closure % and the average days to close; the Transmittal Sheet lists the reports closed out on a chosen day. Templates `build/rlog/ncr.xlsx`, `sor.xlsx`; beside the page `rlog-ncr.js`, `rlog-sor.js`; stored in `ncrlogs` / `sorlogs` with their `...logparts` and `...logmeta`.
- **Standards in the project folder:** `07. Project Logs` holds the four standard workbooks in the application's current format. When the format changes here, write the new templates there and move the old files to `07. Project Logs/Previous Formats` with the date in the name.
- **Generate MSRA:** saves `MS Project - <code> - <name>.json`, a whole project for the Oxypro MSRA Generator (its project file format, version 1): the project name, code, emirate, client, consultant (the lead consultant, or the MEP consultant; a choice when there are both), main contractor and MEP contractor in capitals, the client, consultant and main contractor logos (PNG, up to 700 px), a cover photo of your choice and the Generator's standard list of 76 Method Statements (`build/msra-gen-std.json`, from its repository data). In the Generator: **Open project** (it replaces the project open there). The two apps are not linked: the file is the hand-off.
- **Company logos:** one logo per company (client, consultant, contractor), shown on every project with that company; editors add, replace or remove them on the project.
- **PQP details and file:** opens [PQP Maker](https://markwendelllontocdotcom.github.io/MEP-PQP-Maker/) with the project's PQP already created (the cover photo goes by copy and paste), or saves a PQP file.
- **HSE:** sends the project's details to HSE Plan Maker for the Project HSE Plan, with the main photo, another library photo or no photo as the cover. **Save HSE Plan file** saves them as `<code> - <name> - HSE Plan details.json`; in HSE Plan Maker choose Import project and pick the file. **Open in HSE Plan Maker** opens [HSE Plan Maker](https://markwendelllontocdotcom.github.io/HSE-Plan-Maker/) with the project in its link and copies the cover photo: HSE Plan Maker asks you to paste it (Ctrl+V), as PQP Maker does.
- **MSRA Log:** each project's Method Statement Submittal Log in the Oxypro template (The Borough): Summary, seven discipline logs (MEC, PLU, ELE, ELV, FF, LPG, MEP), the planner's MSL and the master list. Start from the standard list of 72 method statements, the project's MSL or an empty log; edit, save to the library, save as Excel or PDF and print. Set in Calibri, like the rest of the app.
- **Master List:** add projects, import from the Projects Master List (Excel) and export the whole list in the same layout.
- **View:** Light, Dark or Auto. The PROJECT LIBRARY title goes back to the list from any page. About explains the app and lists the changes.
- **Icon:** the Oxypro Library open book, used for the browser tab, the home-screen shortcut and About (the book alone at 16 to 32 px, where the words cannot be read).

## Who can do what

- Anyone with the link can view projects, make presentations and download files.
- The artifact's owner and editors can add and change projects, photos and MSRA Logs.
- Claude cannot open the print window, so Print makes a print-ready PDF.

## Repository layout

| Path | What it is |
|---|---|
| `src/library.html` | The Library page (HTML, CSS and JavaScript in one file) with placeholders for the embedded assets |
| `src/msra/` | The MSRA Log: `core.js` (standard list, counts, MSL reading and matching), `xlsx.js` (Excel in the template layout, ExcelJS), `pdf.js` (PDF, jsPDF + AutoTable), `ui.js` (the page), `msra.css` |
| `src/rlog/` | The WIR, MIR, NCR and SOR Logs: `core.js` (model, counts, reference numbers), `xlsx.js` (fills the standard workbook, JSZip), `ui.js` (the page), `rlog.css` |
| `build.py` | Builds `dist/Oxypro Project Library.html` (Claude) and `docs/` (GitHub edition): inlines the logos, fonts, MSRA code and the MSRA standard |
| `build/assets.json` | Logos (light and dark) and Carlito regular and bold (Calibri's letter widths), base64 |
| `build/app-icon-512.png`, `build/app-icon.json`, `build/favicon.ico` | The app icon (512 px), its 32, 128 and 180 px versions (base64) and the website's favicon |
| `build/msra-assets.json` | The MSRA standard (72 method statements and The Borough's material list), the Oxypro logo used in the log, base64 (its Open Sans fonts are no longer used) |
| `dist/` | The built page, as published to Claude |
| `docs/` | The GitHub edition website: `index.html`, `photos/`, `logos/`, `.nojekyll` and the icons `favicon.ico`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` (built by `build.py`) |
| `src/github/runtime.js` | The GitHub edition's stand-in for Claude's runtime: snapshot projects, MSRA Logs in the browser, downloads |
| `github/snapshot.json` | The projects copied from the live library for the GitHub edition |

## Build and publish

```
python3 build.py
```

Then publish `dist/Oxypro Project Library.html` to the same Claude artifact (same link). The artifact declares the capabilities `db`, `assets`, `downloads` and `user`.

Shared data in the artifact's database:

- `projects/<project no.>`: the project details and `photos` (five slots of `{id, x, y}` or null)
- `settings/cover`, `settings/columns`, `settings/summary`: library-wide settings
- `mslogs/<project no.>`: the whole MSRA Log; `mslogmeta/<project no.>`: `{no, n, updatedAt}` for the project list
- `logos/<company key>`: `{name, id, w, h, updatedAt}`, one per company (key = the name in lower case without punctuation or endings such as LLC / Co.; the image in the asset store)

Libraries are loaded from cdnjs when first needed: jsPDF 2.5.1, PptxGenJS 3.12.0, SheetJS 0.18.5, ExcelJS 4.4.0 and jsPDF-AutoTable 3.8.4. No web fonts are loaded: the app is set in Calibri, with the built-in Carlito where Calibri is not installed.

## Credits

Font: Calibri in the whole app, the presentation pages and the MSRA Log, and in the PowerPoint and Excel files; Carlito (SIL OFL), which has the same letter widths, where Calibri is not installed and inside the PDFs (Calibri cannot be built into a file). Built with jsPDF, jsPDF-AutoTable, PptxGenJS, SheetJS and ExcelJS.
