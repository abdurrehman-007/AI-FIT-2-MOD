"""Conservative shade correction for solid-colour trouser references."""
import cv2
import numpy as np
from PIL import Image


def restore_bottom_shade(preview, garment, edit_mask, parse):
    silhouette = garment.info.get('garment_silhouette')
    if silhouette is None or garment.info.get('worn_reference') or garment.info.get('plain_surface') is False:
        return preview
    ref = np.asarray(garment.convert('RGB'))
    alpha = np.asarray(silhouette) > 220
    if alpha.shape != ref.shape[:2] or not alpha.any():
        return preview
    # Erode anti-aliased edges before sampling the catalogue cloth.
    alpha = cv2.erode(alpha.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    sample = ref[alpha][::8]
    if len(sample) < 160:
        return preview
    tone = np.median(sample, axis=0)
    # Avoid light, neutral, printed, striped and visibly multi-coloured cloth.
    if not 48 <= max(tone) <= 150 or not 18 <= np.ptp(tone) <= 85:
        return preview
    if np.mean(np.max(np.abs(sample-tone), axis=1) > 36) > .018:
        return preview
    editable = np.asarray(edit_mask) > 192
    rgb = np.asarray(preview.convert('RGB'))
    cloth = np.isin(parse(preview), (9,12)) & editable
    distance = cv2.distanceTransform(cloth.astype(np.uint8), cv2.DIST_L2, 3)
    core = distance > max(3, min(preview.size)*.006)
    if core.sum() < max(128, core.size*.008):
        return preview
    current = np.median(rgb[core][::4], axis=0)
    gap = float(np.mean(tone-current))
    if gap < 17 or gap > 75:
        return preview
    # Only correct darkening of the same hue. Retain shading and seam contrast.
    to_hsv = lambda x: cv2.cvtColor(np.uint8([[x]]), cv2.COLOR_RGB2HSV)[0,0]
    h1,s1,_ = map(int,to_hsv(tone)); h2,s2,_ = map(int,to_hsv(current))
    if min(s1,s2) < 40 or min(abs(h1-h2), 180-abs(h1-h2)) > 11:
        return preview
    blend = np.minimum(distance / max(3,min(preview.size)*.004),1.0)
    delta = np.clip((tone-current)*.67,0,32)
    return Image.fromarray(np.uint8(np.clip(rgb+blend[:,:,None]*delta,0,255)))
