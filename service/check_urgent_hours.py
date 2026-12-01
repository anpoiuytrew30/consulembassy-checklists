import sys
from datetime import datetime, timezone, timedelta
sys.path.insert(0, sys.argv[1])
from consulembassy import pricing
msk = timezone(timedelta(hours=3))
cases = [
    (datetime(2026, 12, 7, 7, 59, tzinfo=msk), False),   # пн до открытия
    (datetime(2026, 12, 7, 8, 0, tzinfo=msk), True),     # пн открытие
    (datetime(2026, 12, 11, 21, 59, tzinfo=msk), True),  # пт перед закрытием
    (datetime(2026, 12, 11, 22, 0, tzinfo=msk), False),  # пт закрытие
    (datetime(2026, 12, 12, 12, 0, tzinfo=msk), False),  # сб
    (datetime(2026, 12, 13, 12, 0, tzinfo=msk), False),  # вс
    (datetime(2026, 12, 9, 15, 0, tzinfo=msk), True),    # ср
]
bad = [(c[0].isoformat(), c[1]) for c in cases if pricing.urgent_open(c[0]) != c[1]]
print("ПРОВЕРКА ВРЕМЕНИ, ошибки:", bad)
print("CHECK_OK" if not bad else "CHECK_FAIL")
