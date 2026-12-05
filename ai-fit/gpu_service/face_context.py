"""Pin facial anchors only when protected source pixels are demonstrably fixed."""
import numpy as np
from pose_geometry import visible


def stable_face_context(before, after, source, preview, neck_anchor='mouth'):
    """Avoid mouth/nose detector drift from a changed shirt, not true neck drift.

    Shoulders and every other generated body point remain untouched. Pixel
    agreement is checked before JPEG encoding at all three visible source
    facial anchors, so unchanged face location is evidence, not an assumption.
    """
    if source is None or source.size!=preview.size or len(before)!=33 or len(after)!=33:
        return after
    if not all(visible(before[i],.5) for i in (0,9,10)):
        return after
    radius=max(2,round(min(source.size)*.006))
    original=np.asarray(source.convert('RGB'),dtype=np.int16)
    output=np.asarray(preview.convert('RGB'),dtype=np.int16)
    for index in (0,9,10):
        x=round(before[index].x*(source.width-1));y=round(before[index].y*(source.height-1))
        left,right=max(0,x-radius),min(source.width,x+radius+1)
        top,bottom=max(0,y-radius),min(source.height,y+radius+1)
        delta=np.max(np.abs(original[top:bottom,left:right]-output[top:bottom,left:right]),axis=2)
        if delta.size<9 or np.mean(delta<=1)<.99:
            return after
    adjusted=list(after)
    for index in ((0,) if neck_anchor=='nose' else (9,10)):
        adjusted[index]=before[index]
    return adjusted
