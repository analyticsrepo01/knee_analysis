---
name: dicom-mri-report
description: Analyse an MRI DICOM study (knee or other joint) and produce a de-identified, annotated HTML + PDF report. Use when the user provides DICOM files/zip or asks to read an MRI scan and write up the findings.
---

# DICOM MRI → annotated report

Scripts live in `dicom_report/` at the repo root. Always run them with `python -I`.

## 1. Get the data safely
- Viewer share links usually need an auth token; if images won't load, ask the user for the DICOM export (zip).
- Extract each archive into its **own new empty directory**; check member paths for `..`/absolute paths first.
- If several zips are uploaded, compare per-file SHA-256 of contents, not zip bytes (timestamps differ).

## 2. Survey and orient
- `dicom_info.py <dir>` → series, sequence names, frame counts, transfer syntax.
- `render.py <dir> <work>` → `.npy` + numbered contact sheet per series. View each sheet.
- Work out orientation from ImageOrientationPatient / ImagePositionPatient (LPS):
  +x = patient left, +y = posterior, +z = superior. For a **right** knee, larger x = medial.
  Record which end of each series is medial/lateral, anterior/posterior, inferior/superior.

## 3. Read systematically
Use `view.py` to zoom (crop fractions keep aspect). Review, at minimum, for a knee:
menisci (fat-sat sagittal + PD), ACL/PCL (mid-sagittal), collaterals (coronal), bone marrow
(T1 + STIR), cartilage/joint space, patellofemoral (axial), effusion, Baker's cyst (axial
posteromedial between medial gastrocnemius and semimembranosus). Confirm every finding in
≥2 planes. Measure fluid lesions with `measure.py`. Be explicit about uncertainty and slice
thickness limits; never overstate.

## 4. Write `case.json`
Copy `examples/knee/case.json` and edit: bottom line (plain English), checklist
(`finding` / `minor` / `normal`), figures (series prefix, slice, crop, circle box, labels,
text), questions for the doctor, limitations. Render with `figures.py` and **look at every
figure** - fix circles that land on the wrong structure.

## 5. Build, check, deliver
```
meta.py <dir> <work>/meta.json            # anonymized by default; --keep-phi only for private copies
build_report.py <work> <work>/figs case.json report.html
to_pdf.py report.html report.pdf
check_phi.py <dir> report.html case.json   # must print OK for every file before sharing
```
Screenshot the HTML/PDF and inspect before handing over. State clearly that this is not a
diagnosis and the radiologist's report takes precedence.

## Gotchas
- Never name a script after a stdlib module (`inspect.py` broke playwright via numpy).
- pylibjpeg wheels may force numpy 2 and break pandas; SimpleITK decodes JPEG-lossless DICOM without them.
- Google Drive previews HTML as source - also deliver the PDF.
