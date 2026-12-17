"""Image enhancers compared through the same fixed atom finder.

Every enhancer maps a raw image to an image on the same pixel grid. Parameters are fixed
a priori or chosen on the synthetic validation split only (see configs/).
Shot noise dominates STEM HAADF images, so the non-linear denoisers are applied after an
Anscombe-type variance-stabilising transform with a gain estimated from the image itself.
"""

import numpy as np
from scipy.ndimage import gaussian_filter, median_filter


def _robust_scale(image):
    lo, hi = np.percentile(image, [1, 99])
    s = max(hi - lo, 1e-12)
    return (image - lo) / s, lo, s


def estimate_gain(image):
    """Estimate a Poisson gain g such that var(I) ~ g * mean(I) + c, from local stats.

    Fitted on 8x8 blocks with a high-pass residual; returns (g, c) in image units.
    """
    img = np.asarray(image, float)
    resid = img - gaussian_filter(img, 1.0)
    k = 8
    h, w = (img.shape[0] // k) * k, (img.shape[1] // k) * k
    m = gaussian_filter(img, 1.0)[:h, :w].reshape(h // k, k, w // k, k).mean(axis=(1, 3)).ravel()
    v = resid[:h, :w].reshape(h // k, k, w // k, k).var(axis=(1, 3)).ravel()
    # residual of white noise after subtracting a sigma=1 blur keeps ~0.66 of its variance
    v = v / 0.4387
    A = np.column_stack([m, np.ones_like(m)])
    try:
        # robust: iteratively down-weight outliers (structure leaking into the residual)
        wts = np.ones_like(m)
        for _ in range(3):
            g, c = np.linalg.lstsq(A * wts[:, None], v * wts, rcond=None)[0]
            r = v - (g * m + c)
            s = np.median(np.abs(r)) / 0.6745 + 1e-12
            wts = 1 / np.sqrt(1 + (r / (3 * s)) ** 2)
    except np.linalg.LinAlgError:
        g, c = 0.0, float(np.var(resid) / 0.4387)
    return max(float(g), 0.0), max(float(c), 1e-12)


def anscombe(image, g, c):
    # generalised Anscombe for Poisson-Gaussian noise var = g*I + c
    if g <= 1e-9:
        return image / np.sqrt(c), lambda y: y * np.sqrt(c)
    t = image / g + 3.0 / 8.0 + c / g**2
    fwd = 2.0 * np.sqrt(np.maximum(t, 0.0))

    def inv(y):
        # simple algebraic inverse (unbiased-ish for moderate counts)
        return g * ((y / 2.0) ** 2 - 3.0 / 8.0 - c / g**2)

    return fwd, inv


def gaussian(image, sigma=1.0):
    return gaussian_filter(np.asarray(image, float), sigma)


def median(image, size=3):
    return median_filter(np.asarray(image, float), size=size)


def nlm(image, h_factor=0.8, patch=5, distance=6):
    from skimage.restoration import denoise_nl_means

    g, c = estimate_gain(image)
    y, inv = anscombe(np.asarray(image, float), g, c)
    out = denoise_nl_means(y, h=h_factor * 1.0, sigma=1.0, patch_size=patch,
                           patch_distance=distance, fast_mode=True)
    return inv(out)


def tv(image, weight=0.15):
    from skimage.restoration import denoise_tv_chambolle

    g, c = estimate_gain(image)
    y, inv = anscombe(np.asarray(image, float), g, c)
    return inv(denoise_tv_chambolle(y, weight=weight * np.std(y) * 4))


def wavelet(image):
    from skimage.restoration import denoise_wavelet

    g, c = estimate_gain(image)
    y, inv = anscombe(np.asarray(image, float), g, c)
    return inv(denoise_wavelet(y, sigma=1.0, mode="soft", method="BayesShrink", rescale_sigma=True))


def bm3d_denoise(image):
    import bm3d

    g, c = estimate_gain(image)
    y, inv = anscombe(np.asarray(image, float), g, c)
    return inv(bm3d.bm3d(y, sigma_psd=1.0))


ENHANCERS = {
    "raw": lambda im: np.asarray(im, float),
    "gaussian": gaussian,
    "median": median,
    "nlm": nlm,
    "tv": tv,
    "wavelet": wavelet,
}

try:  # optional
    import bm3d  # noqa: F401

    ENHANCERS["bm3d"] = bm3d_denoise
except ImportError:  # pragma: no cover
    pass
