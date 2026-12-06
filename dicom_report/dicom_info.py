import pydicom, glob, sys
for f in sorted(glob.glob(sys.argv[1]+'/**/*.dcm', recursive=True)):
    d=pydicom.dcmread(f, stop_before_pixels=True)
    g=lambda k: getattr(d,k,'')
    print(g('SeriesNumber'), g('SeriesDescription'), '| frames', g('NumberOfFrames'), '| rows',g('Rows'),g('Columns'), '| TS', d.file_meta.TransferSyntaxUID.name)
    print('   ', g('ProtocolName'), g('BodyPartExamined'), g('Laterality'), g('StudyDescription'), g('Manufacturer'), g('ManufacturerModelName'), g('MagneticFieldStrength'), g('PatientAge'), g('PatientSex'))
