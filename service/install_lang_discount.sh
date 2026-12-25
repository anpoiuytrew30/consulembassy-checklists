#!/bin/bash
# Код выдачи карт: скидка на второй язык. Бэкап, проверка на копии, откат.
CODE=/opt/consul111bot/consulembassy; TS=$(date +%Y%m%d-%H%M%S); W=/root/ld-work; BK=/root/backups
rm -rf $W; mkdir -p $W $BK; cp $CODE/cards.py $W/cards.py && docker cp consul111bot-intake-1:/app/consulembassy/cards.py $W/live.py >/dev/null
if ! cmp -s $W/cards.py $W/live.py; then echo "LD_STOP cards.py в контейнере и на диске разные, ничего не изменено"
else
  python3 -I /root/cl/service/patch_lang_discount.py $W/cards.py | tee $W/p; python3 -I -m py_compile $W/cards.py && python3 -I /root/cl/service/check_lang_discount.py $W/cards.py 2>&1 | tail -3 | tee $W/c
  if grep -q DISC_ALREADY $W/p; then echo "LD_ALREADY"
  elif grep -q PATCH_OK $W/p && grep -q DISC_CHECK_OK $W/c && cp $CODE/cards.py $BK/cards.py.$TS; then
    cp $W/cards.py $CODE/cards.py && docker cp $CODE/cards.py consul111bot-intake-1:/app/consulembassy/cards.py >/dev/null && docker restart consul111bot-intake-1 >/dev/null && sleep 6
    docker ps --format '{{.Names}} {{.Status}}' | grep intake
    if docker exec consul111bot-intake-1 python3 -c "import consulembassy.cards" && [ "$(docker inspect -f '{{.State.Running}}' consul111bot-intake-1)" = true ]; then docker commit consul111bot-intake-1 consul111bot-intake:latest >/dev/null && echo "LD_OK"; else echo "LD_FAIL выполните откат"; fi
    echo "ОТКАТ: cp $BK/cards.py.$TS $CODE/cards.py && docker cp $CODE/cards.py consul111bot-intake-1:/app/consulembassy/cards.py && docker restart consul111bot-intake-1 && docker commit consul111bot-intake-1 consul111bot-intake:latest"
  else echo "LD_STOP проверка не прошла, ничего не изменено"; fi
fi
rm -rf $W; echo LD_DONE
