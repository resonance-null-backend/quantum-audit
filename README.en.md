# Quantum software audit

**Resonance Null Ø** · 27 December 2026 · [Українською](README.md) · [Run the examples](reproduce/README.md)

[Four research notes with interactive examples](https://resonance-null.github.io/research/) · [SWAP in Lean](https://resonance-null.github.io/research/swap/) · [State normalization in Aer](https://resonance-null.github.io/research/norm/)

[Three standard-library Python experiments](reproduce/three-controls.ipynb) · [Open in Colab](https://colab.research.google.com/github/resonance-null-backend/quantum-audit/blob/main/reproduce/three-controls.ipynb)

We checked selected mathematical operations in **six libraries** on a home PC. The work took **2 hours and 27 minutes** from the start of the source checkouts to the last of **18 GitHub submissions**. All checks ran without quantum hardware.

**9 issue reports · 9 proposed fixes**

All 18 submissions were open at the time of this snapshot. Six of the nine pull requests were drafts. None had been merged.

## Two outcomes that add up to 2 instead of 1

In **Qiskit Aer #2556**, we ran one circuit with two simulation methods. The two possible outcomes have probabilities of 64% and 36%. One method produced those values. In the other, both amplitudes had magnitude one.

![Squared amplitude magnitudes. Statevector gives 0.64 and 0.36, totaling 1. MPS gives 1 and 1, totaling 2.](assets/aer-2556.svg)

The chart uses the squared magnitudes from the saved simulation state. For a normalized state they must sum to 1. We can detect the discrepancy before sampling any measurement outcomes.

We then isolated three causes in Aer. Across **768 deliberately selected cases**, the number of discrepancies fell **from 512 to 0** with the three experimental patches combined. All 256 controls matched on every build. The sample cannot estimate the error rate of arbitrary circuits.

[Reproduce all five builds](reproduce/README.md) · [Comparison](evidence/README.md) · [Counts by case](evidence/aer.csv) · [Runnable examples](reproduce/examples.py)

## All 18 submissions

Each link opens the original report or proposal with its current status, supporting evidence and discussion.

### Qiskit Aer · IBM Quantum · issues

- [#2556](https://github.com/Qiskit/qiskit-aer/issues/2556) Initializing two qubits leaves a state with squared norm 2.
- [#2557](https://github.com/Qiskit/qiskit-aer/issues/2557) Initializing the middle qubit disrupts an independent Bell pair on the outer two.
- [#2558](https://github.com/Qiskit/qiskit-aer/issues/2558) A stale qubit order moves the output from index 2 to index 4 after a full reset and preparation.

### Qiskit · IBM Quantum · issues

- [#17941](https://github.com/Qiskit/qiskit/issues/17941) After exchanging subsystems of different dimensions, a ket points to index 2 while the corresponding density matrix gives the correct index 3.
- [#17942](https://github.com/Qiskit/qiskit/issues/17942) A conversion changes the partition from 4 × 2 to 2 × 2 × 2, changing the reported Schmidt rank from 1 to 2.
- [#17943](https://github.com/Qiskit/qiskit/issues/17943) Unitarity checks disagree across equivalent representations of one channel.

### Cirq · Google Quantum AI · issues

- [#8705](https://github.com/quantumlib/Cirq/issues/8705) Reordering summands changes a matrix. Sharing a qubit can even inflate a 4 × 4 matrix to 8 × 8.
- [#8706](https://github.com/quantumlib/Cirq/issues/8706) Parameter resolution loses a phase, changing a control measurement probability from ½ to 1.
- [#8707](https://github.com/quantumlib/Cirq/issues/8707) Adding controls turns a three-level target into a two-level target.

### PennyLane · Xanadu · draft PRs

- [#10867](https://github.com/PennyLaneAI/pennylane/pull/10867) Preserve the relative phase when simplifying U2 so that a control expectation retains its sign.
- [#10868](https://github.com/PennyLaneAI/pennylane/pull/10868) Compute eigenvalues for each batch entry even when two axes have equal lengths.
- [#10869](https://github.com/PennyLaneAI/pennylane/pull/10869) Keep consecutive shots together. For 0, 0, 1, 1 the two Z means should be +1 and −1.

### QuTiP · draft PRs

- [#3239](https://github.com/qutip/qutip/pull/3239) Apply channels in Choi and χ representations correctly to a subsystem.
- [#3240](https://github.com/qutip/qutip/pull/3240) Correct a trace preservation check that can reject the identity channel.
- [#3241](https://github.com/qutip/qutip/pull/3241) Reduce numerical cancellation in the entanglement measure for strongly squeezed states.

### Lean-QuantumInfo · PRs

- [#40](https://github.com/Timeroot/Lean-QuantumInfo/pull/40) Fix a SWAP that left both qubits in place and prove its action on arbitrary amplitudes.
- [#41](https://github.com/Timeroot/Lean-QuantumInfo/pull/41) Correct a criterion that classified the perfect five-qubit code as degenerate.
- [#42](https://github.com/Timeroot/Lean-QuantumInfo/pull/42) Preserve QASM gate resolution so a local declaration of the same name cannot replace a gate.

## How we checked

For each case we recorded the source revision and expected result. We compared the output with an independent formula, an equivalent representation or a proof in Lean. Where possible we restored the original code and checked that the failure returned.

This repository contains CPU examples for all nine issues. The nine PRs link to their implementation and tests. For Aer #2556–2558 we also publish three patches and a [runner](reproduce/run_all.sh). The patches are intended for reproducing the experiment on the pinned Aer revision.

**Submitted by** [resonance-null](https://github.com/resonance-null). OpenAI Codex assisted with investigation, implementation, tests and writing. This is an independent audit. Upstream maintainers decide which changes to accept.

[Source revisions and status snapshot](evidence/github.json) · [Resonance Null audits](https://github.com/resonance-null-backend/audits)
