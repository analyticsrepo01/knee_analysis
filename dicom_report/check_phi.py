"""Fail if any identifying DICOM value appears in the given output files.

Usage: python -I check_phi.py <dicom_dir> <file> [<file> ...]

Pulls name, patient ID, birth date, study date, institution, physicians,
accession number and Study/Series UIDs from the source DICOMs, then searches
the text of each file (outside embedded base64 images) for any of them.
"""
import glob, re, sys
import pydicom

KEYS = ['PatientName', 'PatientID', 'PatientBirthDate', 'StudyDate', 'InstitutionName', 'InstitutionAddress',
        'ReferringPhysicianName', 'PerformingPhysicianName', 'AccessionNumber', 'StudyInstanceUID', 'SeriesInstanceUID']
needles = set()
for f in glob.glob(sys.argv[1] + '/**/*.dcm', recursive=True):
    d = pydicom.dcmread(f, stop_before_pixels=True)
    for k in KEYS:
        v = str(getattr(d, k, '') or '').strip()
        if len(v) >= 4:
            needles.add(v)
            needles.update(p for p in re.split(r'[\s^.,/]+', v) if (len(p) >= 4 and not p.isdigit()) or len(p) >= 6)
    sd = str(getattr(d, 'StudyDate', ''))
    if len(sd) == 8:
        needles.update({f'{sd[6:]}-{sd[4:6]}-{sd[:4]}', f'{sd[:4]}-{sd[4:6]}-{sd[6:]}', f'{sd[6:]}/{sd[4:6]}/{sd[:4]}'})

bad = 0
for path in sys.argv[2:]:
    text = open(path, errors='ignore').read()
    text = re.sub(r'data:image/[a-z]+;base64,[A-Za-z0-9+/=]+', '', text)
    hits = sorted(n for n in needles if n.lower() in text.lower())
    print(('FAIL ' if hits else 'OK   ') + path + (f'  -> {hits}' if hits else ''))
    bad += bool(hits)
sys.exit(1 if bad else 0)
