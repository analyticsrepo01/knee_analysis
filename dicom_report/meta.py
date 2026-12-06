"""Extract per-series acquisition metadata from enhanced (multi-frame) MR DICOMs.

Usage: python -I meta.py <dicom_dir> <out.json> [--keep-phi]

By default the study block is de-identified: name, patient ID, UIDs, dates,
times and institution are dropped and age is reduced to a decade band.
Pass --keep-phi only for private reports that will never be shared.
"""
import glob, json, sys
import pydicom

src, out = sys.argv[1], sys.argv[2]
keep_phi = '--keep-phi' in sys.argv


def find(ds_list, keyword):
    for ds in ds_list:
        for el in ds.iterall():
            if el.keyword == keyword:
                return el.value
    return ''


def age_band(age):
    try:
        n = int(str(age).rstrip('YMWD'))
        return f'{n // 10 * 10}s'
    except ValueError:
        return 'unknown'


res, d = {}, None
for f in sorted(glob.glob(src + '/**/*.dcm', recursive=True)):
    d = pydicom.dcmread(f, stop_before_pixels=True)
    pf = d.PerFrameFunctionalGroupsSequence
    groups = [d] + list(getattr(d, 'SharedFunctionalGroupsSequence', [])) + [pf[0]]
    res[f'{d.SeriesNumber}_{d.SeriesDescription}'] = dict(
        series=int(d.SeriesNumber), desc=str(d.SeriesDescription), frames=int(d.NumberOfFrames),
        rows=int(d.Rows), cols=int(d.Columns),
        px=[round(float(x), 3) for x in find(groups, 'PixelSpacing')],
        thk=round(float(find(groups, 'SliceThickness') or 0), 2),
        spacing=round(float(find(groups, 'SpacingBetweenSlices') or 0), 2),
        tr=str(find(groups, 'RepetitionTime')), te=str(find(groups, 'EffectiveEchoTime') or find(groups, 'EchoTime')),
        positions=[[round(float(v), 1) for v in fr.PlanePositionSequence[0].ImagePositionPatient] for fr in pf])

study = dict(age=age_band(d.PatientAge), sex=str(d.PatientSex), desc=str(getattr(d, 'StudyDescription', '')),
             scanner=f'{d.Manufacturer} {d.ManufacturerModelName} {d.MagneticFieldStrength}T',
             anonymized=not keep_phi)
if keep_phi:
    study.update(name=str(d.PatientName), pid=str(d.PatientID), age=str(d.PatientAge), date=str(d.StudyDate),
                 inst=str(getattr(d, 'InstitutionName', '')), uid=str(d.StudyInstanceUID))
res['_study'] = study
json.dump(res, open(out, 'w'), indent=1)
print(f'{len(res) - 1} series -> {out} (anonymized={not keep_phi})')
