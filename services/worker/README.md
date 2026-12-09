# DialNest Background Worker (`services/worker`)

Celery asynchronous worker entry point sharing domain and infrastructure modules with `services/api`.
Never duplicate business logic inside worker tasks; invoke shared application/domain services instead.
