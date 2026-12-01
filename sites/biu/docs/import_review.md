# BIU instrument import — review notes

First import of the Biomedicum Imaging Unit records, read on 2026-12-01 from:

- the helsinki.fi instrument pages,
  <https://www.helsinki.fi/en/infrastructures/bioimaging/biu/instruments>
  (names, rooms, short descriptions, photos, and the links to the wiki);
- the BIU wiki category pages, each with one section per instrument:
  Confocal microscopy (modified 2026/11/25), Super-resolution (2025/08/20),
  Widefield microscopy (2026/11/09), Light sheet microscopes (2025/07/23) and
  High-content screening systems (2024/03/13), under
  <https://wiki.helsinki.fi/xwiki/bin/view/biu/Biomedicum%20Imaging%20Unit/Instruments/>.

Each YAML file names its wiki section and helsinki.fi page. Nothing was taken from
vendor data sheets. `docs/ledger_gaps.md` is the generated list of fields the tools
still need; this page adds what that list cannot show.

## What was imported

14 records in `instruments/`, 13 photos in `assets/images/` (rights in
`assets/image_rights.json`: source page recorded, photographer not recorded).

Not imported:

- **Nikon Eclipse Ti-E with Alveole Primo** (room B502b). The wiki says its widefield
  fluorescence option is no longer operational and it is used for Primo patterning
  only. With no working imaging path there is no valid active record to write. Its photo
  is on helsinki.fi (`Nikon_Ti-E_Primo_1920_1200.jpg`), and its wiki tables contain
  unreadable placeholder cells ("* * *").
- **Imaging workstations 1-3, BIU 3D VM, HELMI 3D VM**: analysis computers, not
  microscopes.
- The **In Vivo Imaging Instruments** page lists no instruments.

Zeiss Elyra 7 has no photo: its helsinki.fi image shows generic binocular oculars.

## Source discrepancies found

- **Andor Dragonfly**: helsinki.fi describes the stand as a Nikon Eclipse **Ti2**, but the
  widefield page heading says "Nikon Eclipse **Ti-E** with Andor Dragonfly". The wiki does
  not name the stand.
- **Nikon Ti-E with Primo**: the photo alt text says "upright"; the wiki says inverted.
- **Zeiss LSM 880**: helsinki.fi names a PicoQuant FLIM detector, and the wiki keywords
  include multiphoton, but neither a FLIM detector nor a multiphoton laser is listed.
- **Nikon Eclipse Ti-E for Optogenetics**: "optogenetics" appears only in the helsinki.fi
  name and photo; no optogenetics hardware is described.
- **ImageXpress Pico**: helsinki.fi lists a Texas Red cube; the wiki lists DAPI, FITC,
  TRITC and Cy5 only.
- Typos copied as written and flagged in the records: OMX "405 nn", "AquireSR";
  LSM 880 main beam splitters "MBS 458/461" and "MBS T89/R20".
- Rooms are given only on helsinki.fi (the wiki states none except for the OMX and Elyra).

## Interpretation choices to check

These follow from the recorded text but are not stated in so many words. Each is
easy to revert.

- **Objective correction class** comes from the designation: `Plan-Apochromat`,
  `Plan Apo`, `HC PL APO`, `UPlanSApo`, `PlanApo N` mean plan apochromat;
  `C-Apochromat`, `Apo N`, `Apo LWD`, `SR Apo TIRF` mean apochromat (the wiki marks the
  last two "not plan corrected"); `Plan Fluor`, `LPlan Fluor`, `EC Plan-Neofluar`,
  `HC PL Fluotar` mean plan fluorite; `Fluotar` and `S Fluor` mean fluorite; `N Plan`
  means plan achromat.
- **Filter notations converted**: ImageXpress Pico nm ranges become centre/width (e.g.
  350-390 nm = 370/40); Dragonfly imaging filters written "445 -46 nm" are read as 445/46.
- **Routes authored from listed parts.** Where the wiki lists no beam splitter or
  emission optics between the lasers and the detectors (LSM 880 secondary splitters, SP8 X,
  Stellaris, OMX, Dragonfly camera choice), the fork is a placeholder element named
  "… (not documented)", not a component. The Elyra's fork is the named DuoLink.
- **Transmitted-light paths** (Axio Imagers, EVOS, Pico, Thunder Model Organism) use a
  source whose lamp type is not stated; the Axio Imager camera choice follows the wiki
  ("AxioCam 105 colour for transmitted light").
- **Axio Imager 2** is derived from the Axio Imager 1 record, as the wiki says they are
  nearly identical apart from the ApoTome and the Kromnigon filter. The ApoTome is recorded
  as optical sectioning on the widefield path; the module vocabulary has no ApoTome term.
- **Dragonfly pinhole** is recorded as 40 um, with the 25 um option in the notes; the
  schema holds one value.
- **Thunder 3D Cell Culture**: the 440 nm and 510 nm Spectra X lines, marked "NO CUBE",
  are recorded as sources but not placed on the quad-cube path.
- Lamp types are left blank where the wiki gives only a product name (HXP 120 V,
  TL5000), and the EVOS manufacturer is blank.

## Questions for BIU staff

Short questions per microscope, for Slack. They ask only for what the wiki and
helsinki.fi do not already say.

**All instruments**
- What is the acknowledgement text users should put in papers, and which page should
  "contact BIU staff" links go to?
- Is there a spare-objective list (objectives not mounted on any microscope)?

**Zeiss LSM 880 (B502b)**
- Is the PicoQuant FLIM detector still installed, and is there a multiphoton laser? If
  so, which models?
- Which lamp feeds the T-PMT for brightfield/DIC, and which light source is used with
  the VIS-mode filter sets 49, 38, 43 and 50?
- Which ZEN version is installed?
- Are "MBS 458/461" and "MBS T89/R20" correct as written?

**Leica TCS SP8 X (A123b)**
- Which acquisition software and LAS X version does it run?
- Is there an AOBS or which main beam splitters are installed? Is the scanner galvo,
  resonant or both?
- Which inverted stand is it (e.g. DMi8)?

**Leica Stellaris 8 FALCON / DLS (B501b)**
- How is the DLS light sheet set up (which objectives/mirrors), so it can be recorded as
  its own path?
- Is there an AOBS, and which lamp feeds transmitted light?

**Andor Dragonfly 505 (A509a2)**
- Is the stand a Nikon Eclipse Ti2 or Ti-E?
- Which filter wheel serves which camera (Zyla 4.2 / iXon 888)?
- How is TIRF done on this system (which laser path/objective), so it can be recorded?
- Which light source is used with the eyepiece filters (DAPI-50606, GFP-30309, ...)?

**GE DeltaVision OMX SR (A123b)**
- Make and model of the three sCMOS cameras, and the emission filters/dichroics per
  camera?
- Laser powers for 405, 488, 568 and 640 nm?

**Zeiss Elyra 7 (B501b)**
- Is there a photo of the Elyra itself for the dashboard?
- Which dichroics and emission filters split light between the two ORCA-Fusion BT cameras
  on the DuoLink?

**Molecular Devices ImageXpress Pico (A509a2)**
- Is there a Texas Red cube (helsinki.fi) in addition to DAPI, FITC, TRITC and Cy5 (wiki)?
- Which CellReporterXpress version is installed, and who makes the objectives?

**LaVision BioTec Ultramicroscope II (B504b)**
- Which detection objective(s) and acquisition software (and version) does it use?
- Which light-sheet configuration (single/double-sided) is installed?

**EVOS (B504b)**
- Which EVOS model is it (e.g. EVOS FL), and is any software version known?

**Zeiss Axio Imager 1 and 2 (B502b)**
- Which Axio Imager models are they (e.g. Z1, Z2, M2)? Which ZEN 2 version?
- Which lamp provides transmitted light, and does Axio Imager 2 also have dark field?
- What are the bands of the 25HE DAPI/FITC/TxRed triple set?

**Leica Thunder Imager Model Organism (A123b)**
- NA and immersion of the 1x PlanApo and 5x FluoCombi III HR objectives?
- Which LAS X version is installed, and which stage-top incubator is used?

**Leica Thunder Imager 3D Cell Culture (B115a2)**
- What immersion does the 63x/1.1 IMM objective use (water, glycerol)?
- What are the bands of the quad cube DFT51011?
- Is there a transmitted-light lamp for the phase objectives?

**Nikon Eclipse Ti-E for Optogenetics (B115a1)**
- Which NIS-Elements version is installed, and which Spectra X lines are fitted?
- Is any optogenetics hardware attached, or does the name refer only to its use?
- Which lamp provides transmitted light?

**Nikon Eclipse Ti-E with Primo (B502b)**
- Should the Ti-E with Primo appear in the inventory as a patterning-only instrument, or
  stay out until imaging works again?

When a change took effect matters too (a new objective, a software upgrade): please say
when, and how that date is known. Git commit dates are not installation dates.
