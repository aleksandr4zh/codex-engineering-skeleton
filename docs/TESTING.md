# Проверки CES (v0.1.0–v0.4.0)

## Автоматический набор

Запуск: `python -X utf8 -m unittest discover -s tests -v`.

Тесты используют только временные каталоги и подменённый HOME. Проверяют синтаксис TOML/skills, dry-run, project-only Full Replace, сохранение исходников и чужой конфигурации, отказ при symlink и неправильном корне, сохранение памяти при повторной установке, разделение проектных идентификаторов, snapshot/delta hooks, очередь кратких записей, PASS/FAIL универсального валидатора и владение глобальными skills. В полном прогоне среды подготовки возник тайм-аут; отдельные тесты, перечисленные в отчёте ниже, завершились успешно. Нативный Codex и Mnemosyne в этой среде не были установлены; реальное взаимодействие с LLM, MCP и GitHub не проверено.

## Приёмка в целевой среде

1. На одноразовом Git-проекте выполните dry-run, затем установку. Убедитесь, что чужая глобальная конфигурация и другой проект неизменны.
2. Запустите Codex в проекте, подтвердите доверие hooks и проверьте доступность именованных ролей, skills и MCP. Делегируйте bootstrap. Проверьте фактическое подключение Mnemosyne и общую память для worktrees.
3. Попросите оператора сохранить тестовое решение. Откройте новый чат в том же проекте и задайте вопрос о решении без handoff. Убедитесь, что snapshot и релевантный recall работают; проверьте pending receipts.
4. Подготовьте маленькую задачу в fixture, настроенный валидатор и базовый коммит. Выполните demo-цикл; подтвердите создание worktree, независимые Maker/Checker, PASS/FAIL и корректные записи в loop-state. Выполните также отрицательную проверку. Live проверьте только в тестовом GitHub-репозитории с разрешёнными внешними действиями.
5. Проверьте, что оператор делегирует и не выполняет инженерную работу. Это поведенческий контракт, не отдельная OS-песочница. Не доверяйте роли как границе авторизации. Проверьте бюджет контекста и перезапуск чата.
6. Проверяйте глобальные установки отдельно. MCP CLI и реальный сервер требуют проверки в вашей версии Codex. Не удаляйте ресурсы, которые используют другие проекты.

## Ограничения

Установщик не делает резервных копий и не является транзакционным. Скелет не гарантирует автоматическую ротацию или отсутствие compaction, фоновое выполнение встроенных субагентов после закрытия родительского чата, а также безусловное соблюдение моделью ролевых инструкций. Автоматическая память зависит от доверенных hooks, доступности Mnemosyne и работы Memory Keeper. На произвольном проекте обязательна настройка валидатора. До v0.4 режимы установки были POSIX-ориентированными; текущая целевая среда — Windows Native.

## Последний локальный прогон (фактический вывод)

```text
test_agents_and_skills_syntax (test_skeleton.SkeletonTests.test_agents_and_skills_syntax) ... ok
test_bounded_receipts (test_skeleton.SkeletonTests.test_bounded_receipts) ... ok
test_dry_run (test_skeleton.SkeletonTests.test_dry_run) ... ok
test_full_replace_project_only (test_skeleton.SkeletonTests.test_full_replace_project_only) ... ok
test_global_owned_skill_only (test_skeleton.SkeletonTests.test_global_owned_skill_only) ... ok
test_hook_snapshot_and_delta (test_skeleton.SkeletonTests.test_hook_snapshot_and_delta) ... 
```

## v0.2.0 — Atomic Task Engineering

Added tests for the two new role definitions, four skills, task templates, installed version marker, template replacement and preservation of task drafts on reinstall; checks for required template fields and strict execution instructions. The older v0.1.0 log above remains historical. Native acceptance: ask Operator to delegate a multi-outcome goal; verify Task Engineer creates independently testable drafts, Task Reviewer rejects an ambiguous draft, revised digest is reviewed, dependent tasks are held, and only approved ready tasks enter the queue. Verify Maker sees full specification and Checker sees no Maker report. Check infrastructure delegation and routine receipt persistence without recursive reviews. This requires actual Codex and is not proved by the static tests.

Локальный прогон v0.2.0: `python -m unittest discover -s tests -v` (Python 3.13.5, Git 2.47.3, временные проекты) — **14/14 OK**, 20.843 s. Нативный запуск ролей Codex и Mnemosyne не выполнялся; семантическая однозначность задания проверяется агентом, не тестом Python.

## v0.3.0 — Workspace, Git & Artifact Lifecycle

Добавлены шесть тестов: установка/обновление артефактных каталогов с сохранением данных и Git-ignore; очистка только временного каталога конкретной задачи; отказ без подтверждения завершения или при оставшемся worktree; отказ для незарегистрированного каталога или некорректного ID; защита от symlink, вложенного Git и отслеживаемых файлов; отказ установки при symlink в артефактном каталоге. Проверка 19 ролей и новых полей шаблона расширена.

Локальный прогон: первые 16 тестов завершились OK, общий процесс достиг тайм-аута. Оставшиеся четыре (`test_refuse_home`, `test_refuse_nested_repo_path`, `test_refuse_symlink`, `test_validator_fail_closed_and_pass`) отдельно завершились OK. Таким образом, **20/20 тестов прошли в двух прогонах**, но единого завершённого прогона не было.

Приёмка в реальном Codex: выполнить небольшую атомарную задачу, проверить локальный commit и его scope до Checker, затем передачу полного статуса Operator и делегирование Artifact Manager после Act. Проверить обе ветви PASS/FAIL, сохранение evidence/deliverables и памяти, отсутствие временных данных в Git, сохранение файлов другой задачи и отказ удаления при блокере. Для задачи обслуживания скелета проверить те же правила без изменения приложения. Временный каталог не удаляется до подтверждения остановки всех его писателей. Семантическое исполнение агентами, нативные Codex/Mnemosyne/GitHub и автоматическая делегация очистки в рабочей сессии здесь не проверялись. Очистка не является техническим механизмом контроля жизненного цикла процесса; запуск с --finished требует корректного подтверждения вызывающего агента.

## v0.4.0 — Windows Native

Целевая среда: Windows 10/11, локальный NTFS, PowerShell, Python 3.11+, Git for Windows. WSL и Docker не требуются. Установщик CLI отказывается выполнять `--apply` на другой ОС. Все Windows-интеграции проверяются отдельно от платформенно-независимой логики.

В тестовый набор добавлены: генерация Windows hook-команды и UTF-8 snapshot, реальный запуск hooks через PowerShell и cmd.exe с пробелами/кириллицей/апострофом в пути, блокировка реестра и зарезервированные имена устройств, выбор `Scripts/mnemosyne.exe`, сохранение старой конфигурации при неуспешной проверке Mnemosyne, отказ при вложенном reparse point, локальный Git-коммит в worktree и отказ CLI от установки вне Windows. В Windows тесты каталогов используют NTFS junction, а не требующие привилегий символические ссылки. Локальные тесты используют подменённый USERPROFILE/LOCALAPPDATA и временные проекты.

GitHub Actions: `.github/workflows/windows.yml` запускается после push/PR на `windows-latest` с Python 3.11 и 3.13. Ручной `workflow_dispatch` с `mnemosyne_smoke=true` дополнительно устанавливает реальный пакет Mnemosyne и проверяет MCP initialize/list_tools/stats в изолированном тестовом проекте. Это не требует токенов Codex, но требует сетевого доступа к пакетам. Проверка не подтверждает качество recall или работу LLM.

Результат подготовки: в доступной среде (не Windows) выполнены платформенно-независимые проверки и тесты установщика через прямой вызов функции в изолированных каталогах; нативная PowerShell/NTFS-проверка пропущена. Нет подтверждённого запуска GitHub Actions, реального Mnemosyne MCP или Codex на Windows. После коммита проверьте результаты Windows workflow, затем вручную выполните приёмку из раздела выше в одноразовом Windows-проекте. Не используйте основной рабочий проект до успешной приёмки. Не выдавайте переносимые тесты за нативную сертификацию.

Для ручной проверки после установки в PowerShell:

```powershell
Set-Location -LiteralPath 'C:\projects\test-ces'
python -X utf8 .ces/tools/memory.py stats
python -X utf8 .ces/tools/memory.py recall 'test decision' 3 --json
codex.exe
```

Проверьте SessionStart в новом чате и запись/извлечение решения с русским текстом; проверьте локальный Git worktree, PASS и FAIL оригинального LE и отдельное удаление временного каталога после Act. Разрешения Windows sandbox и доступ к глобальным ресурсам выдаются штатно, без отключения песочницы. Если файл удерживается процессом или доступ запрещён, очистка сообщает ошибку, а не обходит ограничения. При аварийном завершении менеджера ресурсный lock-файл может остаться; удалить его можно только после проверки, что соответствующий процесс и операция действительно завершились. Установщик не является транзакцией: ошибка установки памяти до Full Replace сохраняет старые конфигурации, но может оставить частично созданную локальную venv и CES metadata.

Финальный локальный прогон v0.4.0: 28 тестов, **27 OK, 1 skipped** (нативные Windows shells), в трёх группах: 13/13, 7/7 и 7/8 + 1 skipped. Нативный прогон CI пока отсутствует.

## v0.5.0 — два Git и Operational Mode

Добавлены 7 тестов `tests/test_layout.py`: пустая установка и 16 skills; перенос Git с сохранением HEAD, веток, тегов, remote, staged/unstaged/untracked данных, `.github`, `.gitignore`, `.gitattributes`; повторная установка без изменений app; отказ при неоднозначном app, связанных worktrees и вложенном Git; миграция v0.4 с сохранением идентификатора/памяти/state и pending-валидатором; отказ установки внутрь app. Существующий тест Git worktree теперь создаёт ветку из app Git, а hook snapshot проверяет путь app. Существующие проверки безопасности и владения сохраняются.

Локальный результат подготовки v0.5.0: 34 теста успешны, один пропущен (нативные Windows PowerShell/cmd.exe), всего 35 уникальных сценариев. Первые 19 завершились успешно до тайм-аута общего запуска; оставшиеся 15 выполнены отдельно (14 успехов, один пропуск). Дополнительный тест запрета установки внутрь app и три повторные проверки после финальных правок также прошли. Это проверка на временных каталогах в переносимой среде тестов, не нативный Windows-прогон. Производственный CLI по-прежнему разрешает apply только на Windows. Реальные Codex, Mnemosyne и GitHub MCP в v0.5 не запускались. Smoke-скрипт учитывает snake_case/camelCase алиасы статуса MCP; реальный smoke требует отдельного запуска.

Приёмка на Windows: запустите существующий workflow `CES Windows Native` на Python 3.11/3.13, затем на тестовом репозитории с локальными изменениями проверьте dry-run, migration, оба Git roots, сохранение HEAD, remote, staged/unstaged состояния, app-ignore, повторную установку. Проверьте импорт внешней папки без Task Reviewer и отсутствие повторного импорта; разрешённый начальный коммит должен быть только в app Git. Отдельно откройте новый Codex чат в корне, подтвердите trust/hooks, проверьте memory restore, bootstrap и валидатор относительно app worktree. Запустите один demo-цикл в app с настроенным критерием: branch/commit/cleanup должны принадлежать app Git, а CES history оставаться неизменной. Реальное поведение маршрутизации и импорта агентами — проверка интеграции, не результат unit-тестов. При необходимости запустите ручной Mnemosyne smoke workflow.

## v0.5.1 — Source & Binary Management

Добавлен `tests/test_binary_policy.py` (6 сценариев): новый app/bin и Git-изоляция, сохранение исходных bytes `.gitignore` с CRLF и отрицанием правила, отказ при отслеживаемом bin до миграции, отказ при неизвестном содержимом, защита от symlink/junction при обновлении, установленный helper без изменения staged index. Все 6 тестов прошли на портативном тестовом стенде; 7 тестов миграции `test_layout.py` также прошли. Из общего регрессионного прогона `test_skeleton.py` подтверждены первые 9 тестов, после чего прогон прервался по тайм-ауту. Остальные сценарии этой серии не считаются подтверждёнными данным прогоном. Настоящая Windows-среда и полные сборки приложений не использовались: необходимы Windows Actions и интеграционная проверка Codex.

Проверка в PowerShell в корне дистрибутива:

```powershell
python -X utf8 -m unittest discover -s tests -p test_binary_policy.py -v
python -X utf8 -m unittest discover -s tests -v
```

После установки проверить `git -C .\app check-ignore bin/example.exe`, отсутствие отслеживаемых bin-файлов, наличие `/bin/` в базовом app-коммите (после отдельно разрешённого коммита), сборку в назначенном app worktree и локальную публикацию только подтверждённого результата. Отказ при конфликте должен предшествовать перемещению или удалению старой AI-конфигурации.
