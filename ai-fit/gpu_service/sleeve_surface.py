"""Reference-aware detection of contrasting sleeves on plain dark garments."""
import cv2
import numpy as np
from pose_geometry import visible


def contrasting_sleeves(preview, garment, landmarks, edit_mask):
    alpha=garment.info.get('garment_silhouette') if garment is not None else None
    if alpha is None or landmarks is None or len(landmarks)!=33:
        return []
    ref=np.asarray(garment.convert('RGB')); alpha=np.asarray(alpha)>220
    if alpha.shape!=ref.shape[:2] or not alpha.any():return []
    fabric=cv2.cvtColor(ref,cv2.COLOR_RGB2HSV)[alpha]
    # Printed, bright and intentionally contrasting references are ineligible.
    if np.percentile(fabric[:,2],95)>100 or np.percentile(fabric[:,1],90)>65:
        return []
    threshold=max(100,float(np.percentile(fabric[:,2],95))+55)
    output=cv2.cvtColor(np.asarray(preview.convert('RGB')),cv2.COLOR_RGB2HSV)
    editable=np.asarray(edit_mask)>192
    height,width=editable.shape
    failed=[]
    for elbow,wrist in ((13,15),(14,16)):
        if not all(visible(landmarks[i],.65) for i in (elbow,wrist)):continue
        a,b=landmarks[elbow],landmarks[wrist]
        length=np.hypot((a.x-b.x)*width,(a.y-b.y)*height)
        if length<18:continue
        radius=max(2,round(length*.06));unexpected=0
        for fraction in (.25,.45,.65):
            x=round((a.x+fraction*(b.x-a.x))*(width-1))
            y=round((a.y+fraction*(b.y-a.y))*(height-1))
            patch=output[max(0,y-radius):y+radius+1,max(0,x-radius):x+radius+1]
            mask=editable[max(0,y-radius):y+radius+1,max(0,x-radius):x+radius+1]
            if mask.size and mask.mean()>.8:
                unexpected+=bool(np.mean((patch[:,:,2]>threshold)&(patch[:,:,1]<65))>.7)
        if unexpected>=2:failed.append(wrist)
    return failed
