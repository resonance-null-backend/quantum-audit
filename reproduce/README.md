# Як повторити перевірку · Reproduction

[Звіт](../README.md) · [English](../README.en.md) · [Recorded results](../evidence/README.md)

## 1. Дев’ять прикладів · Nine Python examples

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

## 2. Вихідна збірка Aer · Native baseline

Ця частина потребує компілятора C++17 та OpenBLAS. Вона не завантажує і не застосовує виправлень. Скрипт збирає програму в тимчасовому каталозі й читає вихідний код із вказаної копії Aer.

Use the same virtual environment. The probe was tested with GCC 15, GNU ld, OpenBLAS development files and nlohmann-json 3.11.3. This builds one translation unit against the pinned source. It does not need a full Aer build or any GPU hardware.

```bash
git clone --filter=blob:none --no-checkout https://github.com/Qiskit/qiskit-aer.git aer-source
git -C aer-source checkout --detach cb25c0586c2fdbaf62a402d2b7d166b776f4d145
bash reproduce/run_grid.sh aer-source > baseline.txt
python reproduce/check.py baseline.txt
```

The [probe](aer_grid.cpp) prints discrepancies divided by cases for each group. [The checker](check.py) compares all seven baseline rows to the recorded counts. The recorded experimental columns are not replayed by this command. No upstream change is implied.

## 3. Перевірка файлів · Offline consistency

```bash
python3 reproduce/check.py
```

This last command needs only the Python standard library. It checks the two indexes, snapshot, chart inputs and recorded totals. It does not contact GitHub or execute the simulators. Follow the links in the [index](../README.en.md) for current upstream decisions.
