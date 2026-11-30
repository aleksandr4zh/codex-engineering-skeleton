# Проверки CES (v0.1.0–v0.3.0)

## Автоматический набор

Запуск: `python3 -m unittest discover -s tests -v`.

Тесты используют только временные каталоги и подменённый HOME. Проверяют синтаксис TOML/skills, dry-run, project-only Full Replace, сохранение исходников и чужой конфигурации, отказ при symlink и неправильном корне, сохранение памяти при повторной установке, разделение проектных идентификаторов, snapshot/delta hooks, очередь кратких записей, PASS/FAIL универсального валидатора и владение глобальными skills. В полном прогоне среды подготовки возник тайм-аут; отдельные тесты, перечисленные в отчёте ниже, завершились успешно. Нативный Codex и Mnemosyne в этой среде не были установлены; реальное взаимодействие с LLM, MCP и GitHub не проверено.

## Приёмка в целевой среде

1. На одноразовом Git-проекте выполните dry-run, затем установку. Убедитесь, что чужая глобальная конфигурация и другой проект неизменны.
2. Запустите Codex в проекте, подтвердите доверие hooks и проверьте доступность именованных ролей, skills и MCP. Делегируйте bootstrap. Проверьте фактическое подключение Mnemosyne и общую память для worktrees.
3. Попросите оператора сохранить тестовое решение. Откройте новый чат в том же проекте и задайте вопрос о решении без handoff. Убедитесь, что snapshot и релевантный recall работают; проверьте pending receipts.
4. Подготовьте маленькую задачу в fixture, настроенный валидатор и базовый коммит. Выполните demo-цикл; подтвердите создание worktree, независимые Maker/Checker, PASS/FAIL и корректные записи в loop-state. Выполните также отрицательную проверку. Live проверьте только в тестовом GitHub-репозитории с разрешёнными внешними действиями.
5. Проверьте, что оператор делегирует и не выполняет инженерную работу. Это поведенческий контракт, не отдельная OS-песочница. Не доверяйте роли как границе авторизации. Проверьте бюджет контекста и перезапуск чата.
6. Проверяйте глобальные установки отдельно. MCP CLI и реальный сервер требуют проверки в вашей версии Codex. Не удаляйте ресурсы, которые используют другие проекты.

## Ограничения

Установщик не делает резервных копий и не является транзакционным. Скелет не гарантирует автоматическую ротацию или отсутствие compaction, фоновое выполнение встроенных субагентов после закрытия родительского чата, а также безусловное соблюдение моделью ролевых инструкций. Автоматическая память зависит от доверенных hooks, доступности Mnemosyne и работы Memory Keeper. На произвольном проекте обязательна настройка валидатора. Режимы установки и глобальный менеджер ориентированы на POSIX/WSL.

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
