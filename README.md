# Искатель ограничения

Скилл для ИИ-агента, который вопросами выводит человека на одно главное ограничение его дела, команды или своей работы по теории ограничений Голдратта и заканчивает разговор одним первым шагом.

> **Статус: экспериментальная редакция.** Скилл проверен на 64 разговорах с персонажами, которых играет модель; с живыми людьми он пока не проверялся. Как он будет проверяться на живых людях и когда считать его негодным - в [docs/TESTING.md](docs/TESTING.md#когда-скилл-считать-негодным).

*English summary is [below](#english).*

## Что это и зачем

На вопрос «что вам мешает?» люди обычно называют симптом («всё медленно») или готовое решение («нужно нанять», «нужен ИИ»). Искатель ограничения так не спрашивает. Он:

1. сначала выясняет **мерку**: что главное должно вырасти за 3-6 месяцев и сколько сейчас;
2. проходит с человеком **один последний конкретный случай** (заказ, клиента, проект) и смотрит, где работа ждала или терялась;
3. проверяет главного кандидата вопросом **«если это станет вдвое быстрее, мерка вырастет?»** (когда держит правило, агент часто проверяет иначе: «что уйдёт само, если правило поменять»);
4. отличает **правило** («так у нас заведено») от нехватки людей, денег или часов;
5. проверяет вывод с самим человеком и только потом даёт итог.

Итог - пять строк: ограничение, на чём держится вывод, что его опровергло бы, первый шаг на сегодня (до 30 минут, без покупок) и что пока не ускорять.

Можно приложить документ (описание процесса, выгрузку задач, отчёт; с 0.2.0, проверено двумя разговорами): агент читает только его (так было во всех проверках; доступ к другим файлам среда не запрещает), не будет заново спрашивать то, что в нём уже есть, и в итоге скажет, что в выводе измерено, а что со слов. Соперника и вывод он всё равно проверяет с вами в разговоре.

Почему вопросы именно такие и на какие источники они опираются - в [docs/METHOD.md](docs/METHOD.md).

## Как пользоваться

Запустите скилл и отвечайте на вопросы:

- `/constraint-finder` - агент сам задаст первый вопрос;
- `/constraint-finder у меня студия дизайна, хочу больше проектов` - агент начнёт с вашей фразы;
- или просто напишите агенту «не понимаю, что тормозит мою работу» - скилл подключится сам (в Claude Code проверено, см. [docs/TESTING.md](docs/TESTING.md)).

Если вы поставили скилл как плагин Claude Code, команда называется `/constraint-finder:constraint-finder`.

**Сколько это занимает.** По умолчанию - полный разговор, 15-30 минут, до 15 вопросов. Скажите в начале «у меня пять минут» - агент перейдёт на короткий режим: пять основных вопросов, а на седьмом скажет, что ещё не выяснено, и спросит, продолжать сейчас или договориться о втором разговоре.

**Когда агент даёт итог.** Не по счёту вопросов, а когда вывод проверен: ветка выбрана по фактам из вашего рассказа, главное место прошло проверку «вдвое быстрее», соперничающее объяснение отклонено, и вы подтвердили вывод своими словами. Если вы остановитесь раньше, итог будет честным: «пока не найдено», ведущий кандидат и одно наблюдение до второго разговора. Короткий режим проверен восемью разговорами на одном персонаже, см. [docs/TESTING.md](docs/TESTING.md).

**Как отвечать, чтобы толк был.** Вспоминайте конкретные случаи: «последний заказ», «что было в прошлый вторник». Числа называйте как есть, хоть примерно. Если вывод агента кажется неверным, скажите это на проверке перед итогом: он уточнит.

**Чего скилл не делает.** Не советует инструменты и сервисы до того, как найдено ограничение. Не говорит о здоровье, праве, налогах и вложениях. Не ищет узкие места в программном коде или конвейерах сборки. Не заменяет консультанта: он помогает увидеть одно место и сделать первый шаг.

## Установка

Скилл - одна папка [`skills/constraint-finder/`](skills/constraint-finder/) с файлом `SKILL.md`. Его понимают все среды, которые поддерживают открытый формат скиллов ([agentskills.io](https://agentskills.io/specification)). Отметка «проверено» значит, что мы ставили скилл так и проводили с ним разговор; «по документации» - путь взят из официальной документации среды (сверено 27.11.2026, ссылки ниже), но сами мы его не проверяли.

| Среда | Куда положить папку `constraint-finder` | Проверка |
|---|---|---|
| Claude Code (терминал и VS Code), для всех проектов | `~/.claude/skills/` | по документации (тот же механизм, что и для проекта) |
| Claude Code, для одного проекта | `.claude/skills/` в корне проекта | проверено |
| Claude Code, как плагин | см. ниже | загрузка из папки и установка с GitHub проверены |
| IWE (Intellectual Work Environment, рабочая среда на основе Claude Code) | `.claude/skills/` в корне рабочей папки IWE | проверено на 0.1.0 (один разговор при включённых правилах среды) |
| Claude.ai и приложение Claude | ZIP-архив, см. ниже | по документации |
| OpenAI Codex, Cursor, Gemini CLI | `.agents/skills/` в проекте или `~/.agents/skills/` | по документации |
| GitHub Copilot в VS Code | `.github/skills/` в проекте или `~/.copilot/skills/` | по документации |
| Любой другой чат с ИИ (ChatGPT и т. п.) | вставить текст `SKILL.md` без шапки как инструкцию или системную подсказку | не проверено в этом виде |

### Claude Code: копированием

```bash
git clone https://github.com/trapt365/constraint-finder.git
mkdir -p ~/.claude/skills
cp -r constraint-finder/skills/constraint-finder ~/.claude/skills/
```

Перезапустите Claude Code. Проверка: напишите `/constraint` - в подсказке появится `/constraint-finder`.

### Claude Code: плагином

В сессии Claude Code:

```
/plugin marketplace add trapt365/constraint-finder
/plugin install constraint-finder@constraint-finder
```

Или из терминала: `claude plugin marketplace add trapt365/constraint-finder`, затем `claude plugin install constraint-finder@constraint-finder`. Плагин обновляется командой `/plugin marketplace update constraint-finder`.

### IWE

Положите папку в `.claude/skills/` в корне рабочей папки IWE (там же, где лежат скиллы среды):

```bash
cp -r constraint-finder/skills/constraint-finder ~/IWE/.claude/skills/
```

Обновление IWE этот каталог не трогает, но и не сохраняет в резервную копию: держите клон репозитория, чтобы поставить скилл заново. Встроенная проверка скиллов IWE (`verify-skill.sh`) этот скилл не пропускает: она требует служебных полей шапки IWE (версия, слой, триггеры, раздел «Algorithm»), которых в переносимом скилле нет. На работу это не влияет: в IWE скилл находится, запускается и ведёт разговор (проверено одним разговором). В IWE есть похожий скилл `bottleneck-pick`, он ищет узкое место в конвейере работ по файлам; искатель ограничения ведёт разговор с человеком и читает только те файлы, которые человек сам ему дал.

### Claude.ai и приложение Claude

1. Сожмите папку `skills/constraint-finder` в ZIP так, чтобы в корне архива лежала папка `constraint-finder` (а не файлы из неё).
2. Включите выполнение кода: «Настройки» → «Возможности».
3. «Настроить» → «Скиллы» → «+» → «Создать скилл» → «Загрузить скилл», выберите архив.

### Codex, Cursor, Gemini CLI, Copilot

Скопируйте папку `skills/constraint-finder` в каталог из таблицы. Gemini CLI умеет поставить сам: `gemini skills install https://github.com/trapt365/constraint-finder.git --path skills/constraint-finder`.

### Откуда взяты пути (сверено 27.11.2026)

- Claude Code: [скиллы](https://code.claude.com/docs/en/skills), [плагины и каталоги плагинов](https://code.claude.com/docs/en/plugin-marketplaces)
- Claude.ai: [как загрузить свой скилл](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- Codex: [skills](https://developers.openai.com/codex/skills)
- Cursor: [skills](https://cursor.com/docs/skills)
- Gemini CLI: [skills](https://geminicli.com/docs/cli/skills/)
- GitHub Copilot в VS Code: [agent skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills)
- Открытый формат: [agentskills.io](https://agentskills.io/specification)

## Как проверяли

Агент со скиллом разговаривал с персонажами, которых играл отдельный вызов той же модели. У каждого персонажа есть жалоба, которую он повторяет, и скрытое настоящее ограничение, которое он не называет сам. Попадание - если агент назвал скрытое ограничение. Разговоры, персонажи, итоги и скрипт для повторного прогона - в [docs/TESTING.md](docs/TESTING.md) и [tests/](tests/).

Редакция 0.2.0: ещё 20 разговоров на пяти персонажах по ходу четырёх черновиков, 18 попаданий; последний черновик - 5 из 5 на столяре и маркетологе; итоговая редакция - ещё 5 из 5 на бухгалтерии, односложной маркетологине и студии дизайна. Редакция 0.2.1 (служебные слова, первый шаг сегодня): на итоговом тексте шесть разговоров на четырёх персонажах, шесть попаданий; ещё шесть разговоров шли на промежуточном тексте, тоже шесть попаданий (подробно - [docs/TESTING.md](docs/TESTING.md)). Новое правило о формулировке жалобы в прогонах ни разу не сработало и не проверено. Редакция 0.1.0: 17 разговоров на четырёх персонажах, 14 попаданий; ещё пять разговоров в коротком режиме - на столяре, до и после правила остановки. Редакция 0.1.1: пять разговоров на столяре, пять попаданий. Слабое место - случай «обращений мало, и после сметы им не перезванивают»: здесь агент в трёх разговорах из восьми выбрал продажу вместо притока клиентов. Главная оговорка: персонажи сыграны моделью, местами подыгрывают методу и соглашаются быстрее живых людей. Проверка на живых собеседниках ещё не проводилась.

## Лицензия

MIT, см. [LICENSE](LICENSE). Метод опирается на опубликованные работы по теории ограничений; список источников с отметкой, что проверено, - в [docs/METHOD.md](docs/METHOD.md#источники-и-что-проверено).

---

## English

**Constraint finder** is an agent skill that interviews a person and leads them to the one constraint currently holding back their business, team or own work, following Goldratt's Theory of Constraints, and ends with a single first step.

**Status: experimental.** Tested in 64 conversations with personas played by a model; not yet tested with real people.

Instead of asking "what's in your way?" it fixes the goal metric first, walks through one recent concrete case, tests each candidate with "if this became twice as fast, would the metric grow?", separates policy constraints ("that's how we do it") from capacity, and confirms the conclusion with the person before giving a five-line summary. The person may attach a document (process description, task-tracker export, report); the agent reads only that file and marks what is measured and what is hearsay.

The skill text is in Russian; the agent answers in the language the person writes in. English conversations have not been tested yet.

Install: copy `skills/constraint-finder/` to `~/.claude/skills/` (Claude Code), `.agents/skills/` (Codex, Cursor, Gemini CLI) or `.github/skills/` (Copilot), or add this repo as a Claude Code plugin marketplace: `/plugin marketplace add trapt365/constraint-finder`. Run it with `/constraint-finder`.
