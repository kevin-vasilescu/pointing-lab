"""pointing_lab: Fitts' law pointing experiment and ISO 9241-9 analysis."""

from .config import Config
from .effective import effective_id, effective_width, throughput, trial_geometry
from .fitts import fitts_id, predict_mt
from .klm import klm_time, parse_klm
from .stats import bonferroni, mean_ci, paired_test, student_t_cdf, student_t_ppf

__all__ = [
    "Config",
    "fitts_id",
    "predict_mt",
    "trial_geometry",
    "effective_width",
    "effective_id",
    "throughput",
    "student_t_cdf",
    "student_t_ppf",
    "mean_ci",
    "paired_test",
    "bonferroni",
    "parse_klm",
    "klm_time",
]
__version__ = "0.1.0"
