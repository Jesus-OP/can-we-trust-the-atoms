"""Label-free scale normalisation for transfer to images at other magnifications (Wei).

POST-FREEZE EXTENSION (declared): the frozen ParticleLocSeg method assumes column spacings
similar to its development data (≈8–18 px). Images at other magnifications are resampled so
that their dominant lattice period equals TARGET_PERIOD_PX, chosen a priori as the typical
spacing of the synthetic validation scenes (no tuning on any transfer data). The frozen
pipeline runs on the resampled image; coordinates and sigmas are mapped back.
"""

import numpy as np

TARGET_PERIOD_PX = 11.0


def dominant_period(image, lo=4.0):
    """Dominant lattice period (px) from the peak of the radially averaged power spectrum."""
    img = np.asarray(image, float)
    img = img - img.mean()
    h, w = img.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    F = np.abs(np.fft.fftshift(np.fft.fft2(img * win))) ** 2
    yy, xx = np.indices(F.shape)
    fy = (yy - h // 2) / h
    fx = (xx - w // 2) / w
    fr = np.hypot(fy, fx)
    nb = 200
    bins = np.linspace(0, 0.5, nb + 1)
    idx = np.clip(np.digitize(fr.ravel(), bins) - 1, 0, nb - 1)
    prof = np.bincount(idx, F.ravel(), nb) / np.maximum(np.bincount(idx, minlength=nb), 1)
    fc = 0.5 * (bins[1:] + bins[:-1])
    # ignore the low-frequency envelope (periods > half the image) and periods < lo px
    valid = (fc > 2.0 / min(h, w)) & (fc < 1.0 / lo)
    # whiten the 1/f background so the lattice peak dominates
    prof_w = prof * fc**2
    k = np.argmax(np.where(valid, prof_w, -np.inf))
    return float(1.0 / fc[k])


def zoom_factor(image, target=TARGET_PERIOD_PX):
    return float(np.clip(target / dominant_period(image), 0.05, 2.0))


def resample(image, z):
    from skimage.transform import rescale

    if abs(z - 1) < 1e-3:
        return np.asarray(image, float)
    return rescale(np.asarray(image, float), z, order=1, anti_aliasing=z < 1, preserve_range=True)


def to_original(xy, z, shape):
    xy = np.asarray(xy, float).reshape(-1, 2)
    out = (xy + 0.5) / z - 0.5
    out[:, 0] = np.clip(out[:, 0], 0, shape[1] - 1e-3)
    out[:, 1] = np.clip(out[:, 1], 0, shape[0] - 1e-3)
    return out


def run_scaled(method, image):
    from . import pipeline

    z = zoom_factor(image)
    small = resample(image, z)
    r = pipeline.run_method(method, small)
    out = dict(r)
    out["xy"] = to_original(r["xy"], z, image.shape)
    if r.get("sigma") is not None:
        out["sigma"] = np.asarray(r["sigma"]) / z
    if r.get("erased_xy") is not None:
        out["erased_xy"] = to_original(r["erased_xy"], z, image.shape)
    out["zoom"] = z
    return out
