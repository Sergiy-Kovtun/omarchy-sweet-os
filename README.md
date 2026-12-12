# OmaSweet OS — Крок 1: Збірка відкритого ядра на GitHub Actions

Цей стартовий набір компілює ядро для **Redmi Note 10 Pro (`sweet`)** під **Android 17** прямо на GitHub Actions без ПК.

## Як запустити збірку
1. Залий усі файли з цього архіву у свій новий репозиторій на GitHub (зберігаючи структуру папок `.github/`, `kernel/`, `magisk-modules/`).
2. Перейди на вкладку **Actions** у репозиторії → вибери **Build OmaSweet Kernel (Android 17 + NetHunter)** → натисни **Run workflow**.
3. За замовчуванням збирається гілка `17.0` ядра **Spiteful** (`tbyool/android_kernel_xiaomi_sm6150`).
4. Через ~15–25 хвилин у розділі **Artifacts** з'явиться архів `OmaSweet-Kernel-Build` з двома файлами:
   - `OmaSweet-Kernel-sweet-A17.zip` — прошивається через **OrangeFox** (після бекапу `boot` і `dtbo`!).
   - `OmaSweet-WiFi-Modules.zip` — модуль із `.ko` драйверами для зовнішніх USB Wi-Fi адаптерів та утилітою `wifi-fix`.
