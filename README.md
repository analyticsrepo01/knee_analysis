# knee_analysis - DICOM MRI → annotated HTML/PDF report

Turn a raw MRI DICOM export (e.g. a knee study downloaded from a PACS viewer) into a
self-contained, **de-identified** HTML report with annotated key images, per-image scan
details, a structure-by-structure checklist and contact sheets of every series - plus an
A4 PDF that renders anywhere (Google Drive previews PDFs, not HTML).

Built and used with [Claude Code](https://claude.com/claude-code): Claude reads the rendered
slices, writes the findings into a `case.json`, and these scripts do the rest. A ready-made
Claude Code skill is included in `.claude/skills/dicom-mri-report/`.

> ⚠️ **Not a medical device.** Output is an AI-assisted educational review, not a diagnosis.
> Always rely on a qualified radiologist's report.

## Example

[`examples/knee/`](examples/knee/) - right-knee MRI (Philips 1.5T, 7 series, 155 slices),
anonymized. Main finding: small Baker's cyst with mild effusion; ligaments, menisci and bone normal.

- `knee_report_anonymized.html` - download and open in a browser
- `knee_report_anonymized.pdf` - 13-page A4 version
- `case.json` - the findings/figure spec that produced it

The source DICOMs are **not** included.

## Pipeline

```bash
pip install pydicom SimpleITK numpy scipy matplotlib playwright && playwright install chromium

D=path/to/extracted_dicoms   W=work   CASE=examples/knee/case.json
python -I dicom_report/dicom_info.py $D                 # list series, sequences, frames
python -I dicom_report/meta.py $D $W/meta.json          # de-identified metadata (--keep-phi for private use)
python -I dicom_report/render.py $D $W                  # decode -> .npy + contact sheet per series
python -I dicom_report/view.py $W/<series>.npy out.png 5,6,7 0.3:0.7,0.2:0.9   # zoom slices while reading
python -I dicom_report/measure.py $W/<series>.npy 0.27 3.9 13 20 0.5:0.9,0.5:0.95  # size a bright lesion
python -I dicom_report/figures.py $W $CASE $W/figs      # annotated key images from case.json
python -I dicom_report/build_report.py $W $W/figs $CASE report.html
python -I dicom_report/to_pdf.py report.html report.pdf
python -I dicom_report/check_phi.py $D report.html $CASE   # fails if any DICOM identifier leaks
```

Run with `python -I` and keep downloaded DICOMs in their own directory - archives from
external portals are untrusted input.

## De-identification

- `meta.py` drops name, patient ID, dates, institution and UIDs by default; age becomes a decade band.
- Images are re-rendered from pixel data only (no DICOM overlays); check `BurnedInAnnotation` for other modalities.
- `check_phi.py` cross-checks every output against the identifiers in the source DICOMs.
- `.gitignore` blocks `*.dcm`, `*.zip`, `*.npy`, `work/`, `meta.json` and `*_private.*`.

Publish only with the patient's consent.

## License

MIT
