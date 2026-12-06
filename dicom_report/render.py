import SimpleITK as sitk, pydicom, glob, sys, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(src+'/**/*.dcm', recursive=True)):
    d = pydicom.dcmread(f, stop_before_pixels=True)
    name = f"{d.SeriesNumber}_{d.SeriesDescription}"
    arr = sitk.GetArrayFromImage(sitk.ReadImage(f)).astype(np.float32)
    if arr.ndim == 4: arr = arr[..., 0]
    np.save(f"{out}/{name}.npy", arr)
    # orientation of first frame
    try:
        pf = d.PerFrameFunctionalGroupsSequence[0]
        iop = pf.PlaneOrientationSequence[0].ImageOrientationPatient
        ps = pf.PixelMeasuresSequence[0]
        info = f"IOP={[round(float(x),2) for x in iop]} px={ps.PixelSpacing} thk={ps.SliceThickness}"
    except Exception as e: info = str(e)
    print(name, arr.shape, info)
    lo, hi = np.percentile(arr, [1, 99.5])
    n = arr.shape[0]; cols = 6; rows = int(np.ceil(n/cols))
    fig, axs = plt.subplots(rows, cols, figsize=(cols*3, rows*3), facecolor='k')
    for i, ax in enumerate(axs.flat):
        ax.axis('off')
        if i < n:
            ax.imshow(arr[i], cmap='gray', vmin=lo, vmax=hi)
            ax.text(5, 25, str(i+1), color='yellow', fontsize=10)
    plt.subplots_adjust(wspace=0.02, hspace=0.02)
    plt.savefig(f"{out}/{name}_sheet.png", dpi=80, facecolor='k', bbox_inches='tight'); plt.close()
