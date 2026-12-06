# usage: view.py npy out.png "s1,s2,.." [crop y0:y1,x0:x1 as fractions] [cols]
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
arr=np.load(sys.argv[1]); out=sys.argv[2]; sl=[int(s) for s in sys.argv[3].split(',')]
crop=sys.argv[4] if len(sys.argv)>4 and sys.argv[4]!='-' else None
cols=int(sys.argv[5]) if len(sys.argv)>5 else min(3,len(sl))
lo,hi=np.percentile(arr,[1,99.7]); H,W=arr.shape[1:]
rows=int(np.ceil(len(sl)/cols))
ar=1.0
if crop:
    (a,b),(c,d)=[map(float,p.split(':')) for p in crop.split(',')]; ar=(b-a)*H/((d-c)*W)
fig,axs=plt.subplots(rows,cols,figsize=(cols*6,rows*6*ar),facecolor='k',squeeze=False)
for ax in axs.flat: ax.axis('off')
for ax,s in zip(axs.flat,sl):
    im=arr[s-1]
    if crop:
        (a,b),(c,d)=[map(float,p.split(':')) for p in crop.split(',')]
        im=im[int(a*H):int(b*H),int(c*W):int(d*W)]
    ax.imshow(im,cmap='gray',vmin=lo,vmax=hi); ax.text(5,20,f'slice {s}',color='yellow',fontsize=14)
plt.subplots_adjust(wspace=0.02,hspace=0.02); plt.savefig(out,dpi=70,facecolor='k',bbox_inches='tight')
