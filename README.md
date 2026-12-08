# SCUD — модуль-«брусок» для Flipper Zero

Устройство с собственным экраном, аккумулятором и тремя платами:
- **core**: ESP32-S3 + RP2040, экран, питание, microSD, гнездо расширения;
- **HF**: CC1101 (Sub-GHz) и ST25R3916 (NFC 13,56 МГц);
- **LF**: считыватель 125 кГц.

Платы разработаны в KiCad, корпус сгенерирован скриптом и собран в Fusion 360.

> ⚠️ **rev3c заказывать нельзя.** В схеме HF (ST25R3916), в тракте LF и в силовой части core найдены ошибки.
> Подробности — [docs/audit/AUDIT_rev3c.md](docs/audit/AUDIT_rev3c.md), план исправлений —
> [docs/audit/PLAN_rev3d.md](docs/audit/PLAN_rev3d.md). Последняя проверенная в железе ревизия — в `archive/`.

## Состав репозитория

| Папка | Что внутри |
|---|---|
| `hardware/rev3c/` | Платы rev3c: `core3c_final` (44×70, 4 слоя), `hf3c_final` (40×64), `lf3_final` (17×20). Файлы KiCad, 3D-модели `.glb`, механические данные `mech3.json` |
| `hardware/rev3d_wip/` | Начатая переделка HF rev3d: исправленное подключение ST25R3916 и согласование антенны. Разводка не закончена |
| `case/rev3c/` | Корпус: STEP и Fusion `.f3d`, скрипт Fusion `fusion_script/ScudCase3.py`, памятка по печати `PRINT_rev3c.md` |
| `docs/` | Описание rev3 (`README_rev3.md`), рендеры плат, аудит и план rev3d |
| `scripts/pcb/` | Скрипты генерации, расстановки и трассировки плат (KiCad Python API + Freerouting) |
| `scripts/case/` | Генератор корпуса `case_gen3.py`, проверка печатаемости `overhang.py`, выгрузка механики |
| `archive/rev1`, `archive/rev2` | Предыдущие ревизии: KiCad, Gerber, BOM и координаты монтажа |

## Как открыть
- Платы: KiCad 8 или новее, файлы `*.kicad_pro` в `hardware/rev3c/`.
- 3D-вид плат: любой просмотрщик glTF (`.glb`), например https://gltf-viewer.donmccurdy.com.
- Корпус: `case/rev3c/scud_case3.step` в любой CAD; пересборка — скрипт Fusion (Utilities → Scripts and Add-Ins).

## Состояние
- rev3c: трассировка закончена, DRC 0/0, но схема содержит ошибки (см. аудит).
- rev3d: в работе, начато с платы HF.

Даташиты компонентов в репозиторий не включены — их можно скачать с сайтов производителей.
