# Qiskit Aer · 768 перевірок на CPU

[Українською](../README.md) · [English overview](../README.en.md) · [Run the checks](../reproduce/README.md) · [CSV](aer.csv)

У кожній клітинці таблиці вказано **кількість розбіжностей** з еталоном. Для всіх п’яти збірок використовували той самий набір входів. Кожне окреме виправлення прибрало розбіжності лише у своїй групі.

| Група | Випадків | Оригінал | Лише #2556 | Лише #2557 | Лише #2558 | Разом |
|---|---:|---:|---:|---:|---:|---:|
| Ваги підготовленої пари | 96 | 96 | 0 | 96 | 96 | 0 |
| Незалежна пара Белла | 32 | 32 | 32 | 0 | 32 | 0 |
| Повна ініціалізація після одного CX | 192 | 192 | 192 | 192 | 0 | 0 |
| Повна ініціалізація після двох CX | 192 | 192 | 192 | 192 | 0 | 0 |
| Контрольні випадки | 256 | 0 | 0 | 0 | 0 | 0 |
| **Усього** | **768** | **512** | **416** | **480** | **128** | **0** |

### Що саме рахували

- Порівнювали результат низькорівневого симулятора MPS із розрахованим окремо станом трьох кубітів. Для кожної пари амплітуд перевіряли добуток однієї на комплексно спряжену іншу. Це усуває вплив загальної фази, але зберігає помилку нормування.
- Випадок рахували один раз, якщо хоча б один із 64 елементів відрізнявся більш ніж на 10⁻⁹ або різниця була нескінченною чи невизначеною.
- Варіювали два способи сингулярного розкладу, два напрями перестановки кубітів і вісім початкових значень генератора. Для кожної з 32 комбінацій виконали 24 перевірки. Це цільова вибірка з повторами, а не 768 незалежних дефектів.
- До контрольної групи входять 32 підготовки незаплутаної пари, 32 випадки із сусідньою парою Белла та 192 повні ініціалізації без попереднього порушення порядку.
- Номери в заголовках позначають пов’язані звіти. [Інструкція для всіх п’яти збірок](../reproduce/README.md) містить три експериментальні патчі. Скрипт застосовує їх окремо й разом та звіряє всі 35 значень із [CSV](aer.csv). У таблиці вище три контрольні групи об’єднано в один рядок.

### Reading the evidence

Each column counts mismatches on the same inputs. The [runner](../reproduce/run_all.sh) builds the same [C++ probe](../reproduce/aer_grid.cpp) against the original source, each of three isolated experiments (weights, spectator, whole register) and the combined changes. The CSV keeps the three control groups separate, giving seven rows per build. [Reproduce all 35 measurements](../reproduce/README.md).

A case fails if the maximum entrywise absolute error between the two outer products exceeds `1e-9` or is nonfinite. Each outer product has 64 complex entries. The reference comes from direct amplitude placement in logical bit order. No normalization is applied to the output.

Two SVD modes × two swap directions × eight seeds give 32 configurations. Each runs four pair preparations, two spectator checks and three full preparations for each of the six wire permutations. The three control families total 32 + 32 + 192. Repeated settings share inputs. These are targeted comparisons, not independent defect counts or a population error rate.

### Джерела · Sources

- [Вихідна версія Aer · cb25c058](https://github.com/Qiskit/qiskit-aer/tree/cb25c0586c2fdbaf62a402d2b7d166b776f4d145)
- [Результати дев’яти малих прикладів на релізах](observed.json) · [GitHub snapshot and source revisions](github.json)

The Python example for #2556 uses a complex amplitude and calls the public circuit API. The grid exercises the internal C++ MPS implementation with real pair amplitudes. Both tests inspect the saved state directly. The nine Python examples are separate from the 768 grid cases.
