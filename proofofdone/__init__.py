# -*- coding: utf-8 -*-
"""proofofdone — 给智能体交付装上「先定尺子、产物对拍、失败回炉」三件套。

判据前置（criteria）→ 产物验收（acceptance）→ 失败回炉（rework）。
纯 Python 标准库，零第三方依赖；不依赖任何私有基础设施即可运行。
"""

__version__ = "0.1.0"

from .criteria import (  # noqa: F401
    CriteriaSet, Criterion, CriterionResult, CriteriaError,
)
from .acceptance import (  # noqa: F401
    ArtifactRef, AcceptanceReport, accept,
)
from .rework import (  # noqa: F401
    ReworkRecord, ReworkLog, MODES, MODE_CRITERION, negative_criteria,
)
