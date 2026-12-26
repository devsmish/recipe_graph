"""Sentry initialization.

Called once at startup. If SENTRY_DSN isn't set, this is a silent no-op rather than an
error — Sentry is meant to be optional infrastructure
"""

import sentry_sdk

from config import settings


def configure_sentry() -> None:
    dsn = settings.sentry_dsn
    if not dsn:
        return

    sentry_sdk.init(
        dsn=dsn,
        traces_sample_rate=0.0,
        send_default_pii=False,
    )
