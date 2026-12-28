# Як повторити перевірку · Reproduction

[Звіт](../README.md) · [English](../README.en.md) · [Recorded results](../evidence/README.md)

## 1. П’ять збірок Aer · Five native Aer builds

З кореня цього репозиторію запустіть команди нижче. Потрібні Linux, Bash, Git, tar, компілятор C++17, GNU ld, OpenBLAS з файлами для розробки та Python 3.12 з venv. Достатньо CPU. Скрипт бере вихідний код із зафіксованого коміту Aer, тому перемикати гілку або встановлювати Aer не потрібно.

Run from the audit repository root on Linux. We tested with Bash, Git, GNU tar, GCC 15, GNU ld, OpenBLAS development files (libopenblas-dev on Ubuntu) and CPython 3.12.8 with venv. Only the JSON headers require a Python package for this step. No GPU or installed Aer package is needed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install nlohmann-json==3.11.3
git init -q aer-source
git -C aer-source fetch --depth=1 --no-tags https://github.com/Qiskit/qiskit-aer.git cb25c0586c2fdbaf62a402d2b7d166b776f4d145
bash reproduce/run_all.sh aer-source > actual.csv
diff -u evidence/aer.csv actual.csv
```

[run_all.sh](run_all.sh) збирає ту саму [програму C++](aer_grid.cpp) п’ять разів у тимчасових каталогах. Кожна збірка проходить 768 випадків. [Перевірка](check.py) звіряє всі сім груп для кожної збірки, включно з трьома контрольними. Якщо всі значення збігаються, скрипт виводить виміряні дані у форматі CSV, а `diff` нічого не друкує.

| Build | Зміни · Changes | Розбіжності · Mismatches / 768 |
|---|---|---:|
| base | [Original Aer source](https://github.com/Qiskit/qiskit-aer/tree/cb25c0586c2fdbaf62a402d2b7d166b776f4d145) | 512 |
| weights | [#2556 · Pair weights](patches/weights.patch) | 416 |
| spectator | [#2557 · Spectator entanglement](patches/spectator.patch) | 480 |
| whole | [#2558 · Full register order](patches/whole.patch) | 128 |
| joint | All three patches in the order above | 0 |

The runner reads the commit from [the snapshot](../evidence/github.json) and exports its `src/` tree into five temporary directories. It ignores uncommitted changes and leaves your checkout untouched. Each build compiles one standalone C++ probe against the internal MPS code. The checker compares all seven groups per build with [the recorded counts](../evidence/aer.csv) before writing the measured CSV to stdout. Progress and diagnostics go to stderr. A successful `diff` is silent.

The patches are experiments on these inputs. Upstream code and patch context are © IBM and its contributors, distributed under the [Apache License 2.0](patches/LICENSE.txt). The original audit release `v1.0.0` predates the five-build runner. Record the audit commit you used with `git rev-parse HEAD`.

**Лише оригінал · Baseline only** (optional). To run [run_grid.sh](run_grid.sh) on its own, first check out the source in a separate worktree of the repository fetched above.

```bash
git -C aer-source worktree add --detach ../aer-baseline cb25c0586c2fdbaf62a402d2b7d166b776f4d145
bash reproduce/run_grid.sh aer-baseline > baseline.txt
python reproduce/check.py baseline.txt
```

## 2. Дев’ять прикладів · Nine Python examples

Запускати з кореня репозиторію на Linux. Потрібен Python 3.12. Скрипт друкує значення з бібліотек. Збіг зі збереженим файлом означає, що вдалося повторити спостереження, включно з помилками.

Run from the repository root. The recorded environment used CPython 3.12.8 on Ubuntu 25.10 x86-64, CPU only. The comparison includes the original failures. A match means successful reproduction.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r reproduce/requirements.txt
python reproduce/examples.py > observed.json
diff -u evidence/observed.json observed.json
```

[examples.py](examples.py) uses public APIs. The nine keys correspond to GitHub issue numbers.

| Issue | What to compare |
|---|---|
| 2556 | Sum the squared amplitudes. The two nonzero entries should be 0.64 and 0.36. |
| 2557 | The untouched Bell pair must keep probability on both branches. |
| 2558 | A fresh full preparation should select index 2, regardless of earlier gates. |
| 17941 | The ket and density matrix should both select index 3. |
| 17942 | The partition should remain (4, 2). Both Schmidt ranks should equal 1. |
| 17943 | Proportional Kraus operators implement one unitary X channel. Each unitarity check should agree. |
| 8705 | Reordering commuting terms should give zero difference. Shared wires should still give a 4 × 4 matrix. |
| 8706 | Both parameter paths should give probability ½ for the plus outcome. |
| 8707 | The final dimension should stay 3 with one or two controls. |

These observations matched between Qiskit 2.6.3, Aer 0.18.4 and Cirq Core 1.8.0 and the audited source revisions. The script rounds displayed floating-point values to nine decimal places. Package versions, numerical backends or random sampling can change output across installations. The recorded JSON is a comparison aid, not a requirement for later releases to preserve incorrect behavior.

## 3. Перевірка файлів · Offline consistency

```bash
python3 reproduce/check.py
```

This last command needs only the Python standard library. It checks the two indexes, snapshot, chart inputs and recorded totals. It does not contact GitHub or execute the simulators. Follow the links in the [index](../README.en.md) for current upstream decisions.
