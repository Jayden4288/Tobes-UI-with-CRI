"""
Colour quality metrics (CCT, Duv, CRI Ra, R9) using colour-science.

All calculations use CIE 13.3-1995 (Ra) with the Ohno 2013 method for CCT/Duv.
"""

import colour
import numpy as np

from .logger import LOGGER


def compute_metrics(spectrum) -> dict | None:
    """
    Compute CCT, Duv, Ra, R9 from a Spectrum object.

    Returns a dict with keys: cct, duv, ra, r9
    Returns None if the SPD is too weak or calculation fails.
    """
    try:
        sd = spectrum.to_spectral_distribution()

        # ── CCT + Duv (Ohno 2013, CIE 1960 UCS) ─────────────────────────
        XYZ = colour.sd_to_XYZ(sd)
        xy  = colour.XYZ_to_xy(XYZ)
        uv  = colour.xy_to_UCS_uv(xy)
        cct, duv = colour.uv_to_CCT(uv, method='Ohno 2013')

        if not np.isfinite(cct) or cct <= 0:
            return None

        # ── CRI Ra + R9 (CIE 13.3-1995) ──────────────────────────────────
        cri = colour.colour_rendering_index(sd, additional_data=True)
        ra  = float(cri.Q_a)
        r9  = float(cri.Q_as[9].Q_a)

        return {
            'cct': round(float(cct)),
            'duv': round(float(duv), 5),
            'ra':  round(ra, 1),
            'r9':  round(r9, 1),
        }

    except Exception as ex:  # pylint: disable=broad-exception-caught
        LOGGER.debug("cri.compute_metrics failed: %s", ex, exc_info=True)
        return None
