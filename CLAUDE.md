# Правила сайта consulembassy.ru (после поломки вида 25.12.2026)

- Каталоги `/checklists/`, `/r/`, `/cards/`, паспортные услуги собирать ТОЛЬКО `python3 site/build_catalog_live.py <папка сайта>`.
- Старые `build_site.py` и `build_cards.py` на живой сайт не пишут (защита `OLD_LOOK_BLOCKED`), защиту не обходить.
- Скрипты в `service/_ustarelo/` не запускать и новые установщики с них не копировать.
- В конце каждого установщика, меняющего страницы: `bash $R/service/check_newlook.sh /var/www/consulembassy`, успех `NEWLOOK_OK`.
- Перед работой и перед push: `git pull` (параллельные чаты). Без `set -e` и `exit` в скриптах для серийной консоли.
