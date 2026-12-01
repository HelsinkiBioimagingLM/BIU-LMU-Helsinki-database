# LMU instrument import — review notes

First import of the Light Microscopy Unit records, read on 2026-12-01 from:

- the LMU wiki Microscopes list,
  <https://wiki.helsinki.fi/xwiki/bin/view/LMU/Light%20Microscopy%20Unit/Microscopes/>,
  and each instrument's wiki page (linked from each record's header);
- the helsinki.fi instrument pages,
  <https://www.helsinki.fi/en/infrastructures/bioimaging/lmu/instruments>
  (rooms, short descriptions, photos, and the wiki links missing from the wiki list).

Each YAML file names its source pages and their last-modified dates. Nothing was
taken from vendor data sheets. `docs/ledger_gaps.md` is the generated list of fields
the tools still need; this page adds what that list cannot show.

## What was imported

13 records in `instruments/`, 13 photos in `assets/images/` (rights in
`assets/image_rights.json`: source page recorded, photographer not recorded).

Not imported:

- **Zeiss LightSheet Z.1** (room 2037d). Its wiki page links documents only and states
  no hardware. The build rejects an active instrument with no capability, and a
  capability needs a documented light path, so there is nothing valid to record yet.
  The photo is on helsinki.fi (`149546-dsc00560.jpg`) for when the record is written.

## Source discrepancies found

- The wiki Microscopes list links **Aurox Clarity Zeiss** to the Aurox Clarity DMI6000
  page. Its own page is `.../Microscopes/Widefield/Aurox%20Clarity%20Zeiss/`.
- **GE Deltavision Ultra** and **Leica Stellaris 8** have no link in the wiki list; their
  pages are `.../Widefield/Deltavision%20Ultra/` and
  `.../Point%20scanning%20confocal/Leica%20Stellaris%208%20FALCON/`.
- **ONI Nanoimager S** is on helsinki.fi and has a wiki page but is not in the wiki list.
  helsinki.fi marks it "work in progress" and gives no room.
- Room numbers are copied as written; helsinki.fi uses both `2028.1` and `2028,2`.
- The Deltavision Ultra wiki page shows its filters only as an image, and its
  fluorescence light source text is cut off after "Solid State".
- helsinki.fi lists the MolecularDevices Micro with transmitted light and spinning
  disc confocal modes; the wiki documents only the widefield fluorescence channels.

## Interpretation choices to check

These follow from the recorded text but are not stated in so many words. Each is
easy to revert.

- **Objective immersion and correction class** come from the vendor designation:
  no immersion marker means air; `PL APO`, `Plan-Apochromat`, `UPLXAPO`, `UPLSAPO`
  mean plan apochromat; `PL Fluotar`, `Plan-Neofluar`, `Plan Fluor` mean plan
  fluorite; `C-Apochromat` and `Apo LambdaS` mean apochromat; `HC Fluotar L` means
  fluorite. Where the designation does not say (Deltavision, FLoid, ONI), the fields
  are blank.
- **Leica SP8 Upright 25x/0.95** is recorded as a water-dipping objective, from
  helsinki.fi ("dipping water objective"); the wiki says only "water".
- **Aurox Clarity (both)**: scanner type `spinning_disk`, and both a spinning-disc and
  a widefield route through the same LED and filter cubes, from helsinki.fi ("laser
  free structured illumination spinning disc confocal that can be also used as a
  widefield microscope").
- **Confocal routes** run lasers → main beam splitter (where listed) → the
  fluorescence detectors. Where the wiki lists no beam splitter or emission optics
  (SP8 Upright, LSM 990, Celldiscoverer 7 LSM 900), the fork is a placeholder element
  named "… (not documented)", not a component.
- **Olympus FV4000 DIC** is routed white LED → transmitted-light detector.
- **GE Deltavision Ultra brightfield** is routed white LED → camera, from "White light
  LED for transmitted light imaging".
- **SilVIR detectors** (FV4000) have no detector kind: `vocab/detector_kinds.yaml` has no
  matching term. Adding one is a shared vocabulary change and is left for a separate
  decision.
- **Software version**: where the wiki lists a version history, the newest version is
  recorded and the full history is kept in the notes.
- **Zeiss LSM990 stand orientation** is blank. The wiki names the Axio Observer 7 but does
  not say inverted.

## Questions for LMU staff

Short questions per microscope, for Slack. They ask only for what the wiki and
helsinki.fi do not already say.

**All instruments**
- Which building are the rooms in (e.g. 2028.1, 2036a)? Is "2028,2" the same as 2028.2?
- What is the acknowledgement text users should put in papers, and which page should
  "contact LMU staff" links go to?
- Is there a spare-objective list (objectives not mounted on any microscope)?

**Aurox Clarity - Leica (2028.1)**
- Which LED wavelengths does the CoolLED pE-300ultra have?
- What are the dichroics in the four Clarity cubes (CC00401, CC00302, CC00403, CC00408)?
- Does the EL 6000 lamp go through the same cubes to the eyepieces?

**Aurox Clarity - Zeiss (2028.1)**
- Which Zeiss stand is it (model), and is it inverted?
- Which LED wavelengths does the pE-400max have, and which metal halide lamp is used for
  the eyepieces?
- Is the 25x/0.8 Plan-Apochromat Ph2 a dry or an immersion objective?

**GE Deltavision Ultra (2028,2)**
- What is the fluorescence light source (the wiki text stops at "Solid State")?
- Could the filter table in the wiki image be written out as text (names,
  excitation/emission bands)?
- Which acquisition software and version does it run?
- Full designations of the six objectives (e.g. Olympus UPLXAPO 60x/1.42)?

**Leica DM6000B (2028,2)**
- Which lamp and path are used for bright field, polarisation and DIC?
- Is LAS X 3.7.5 the version in use now?

**FLoid (2036d)**
- Is there any acquisition software, or is the FLoid standalone?
- Is it one white LED or one LED per channel?

**Leica TCS SP8 STED 3X CW 3D (2036a)**
- Is the scanner galvo, resonant or both?
- Does the HyD support time gating (gated STED)?
- Which light source feeds the transmitted-light PMT, and is it used for brightfield or
  DIC?
- Is LAS X 3.5.7 still the installed version?

**Leica SP8 Upright (2036b)**
- Is the scanner galvo or resonant? Is there a main beam splitter or AOBS?
- Laser powers for 488, 552 and 638 nm?

**Leica Stellaris 8 FALCON (2027)**
- Which lamp feeds the transmitted-light PMT for DIC with the 63x water objective?
- Is the Okolab cage temperature-controlled as well as CO2/humidity?

**Olympus FV4000 (2036c)**
- Where does the high-power LED fluorescence light go: eyepieces, a camera, or both?
- Is DIC imaged on the transmitted-light detector?

**Zeiss LSM990 LF4D (2018a)**
- Which acquisition software and version (ZEN?) does it run?
- Do the Viluma 7 LEDs and the five widefield filter sets feed the Lightfield 4D camera,
  the eyepieces, or both? Which camera is the Lightfield 4D camera?
- Which light source feeds the transmitted-light PMT?

**Zeiss Celldiscoverer 7 (2037b)**
- What does the IR-LED transmitted illuminator provide (brightfield, phase gradient,
  oblique)?
- How many channels does the LSM 900 GaAsP detection module have?

**MolecularDevices Micro (2037b)**
- Which exact model is it (e.g. ImageXpress Micro Confocal, ImageXpress Micro 4)?
- Which spinning-disc unit and transmitted-light source does it have?
- Which MetaXpress version, and which camera (make/model)?

**ONI Nanoimager S**
- Which room is it in, and which software and version does it run?
- Make and model of the camera and the 100x/1.49 objective?

**Zeiss LightSheet Z.1 (2037d)**
- Could the objectives, lasers, cameras and software be listed on the wiki page? Nothing
  can be recorded until then.

When a change took effect matters too (a new objective, a software upgrade): please say
when, and how that date is known. Git commit dates are not installation dates.
