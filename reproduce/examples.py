"""Nine small observations through the public Python APIs. Run with Python 3.12."""
import json

import cirq
import numpy as np
import sympy
from qiskit import QuantumCircuit
from qiskit.exceptions import QiskitError
from qiskit.quantum_info import (
    Choi, DensityMatrix, Kraus, Operator, Statevector, Stinespring, schmidt_decomposition,
)
from qiskit_aer import AerSimulator


def qiskit_cases():
    # 17941: exchange the digits of a 2 x 3 register. Index 1 maps to 3.
    swap = Operator(np.eye(6)[:, [0, 2, 4, 1, 3, 5]], input_dims=(3, 2), output_dims=(2, 3))
    ket = Statevector.from_int(1, dims=(2, 3))
    indices = [
        int(state.evolve(swap, qargs=[1, 0]).probabilities().argmax())
        for state in (ket, DensityMatrix(ket))
    ]

    # 17942: subsystem 1 is fixed at zero in both components of this product state.
    psi = Statevector((np.eye(8)[0] + np.eye(8)[3]) / np.sqrt(2), dims=(4, 2))
    rho = DensityMatrix(psi)
    ranks = [len(schmidt_decomposition(state, [1])) for state in (psi, rho)]

    # 17943: both Kraus terms implement X. Their squared coefficients sum to 1.
    x = np.array([[0, 1], [1, 0]])
    k = Kraus([0.6 * x, 0.8j * x])
    unitary = {type(c).__name__: bool(c.is_unitary()) for c in (k, Stinespring(k), Choi(k))}
    try:
        unitary["operator_equiv_X"] = bool(k.to_operator().equiv(Operator(x)))
    except QiskitError as err:
        unitary["operator_error"] = str(err)

    return {
        "17941": {"ket_index": indices[0], "density_index": indices[1]},
        "17942": {"recovered_dims": rho.to_statevector().dims(), "ket_and_density_ranks": ranks},
        "17943": unitary,
    }


def squared_amplitudes(qc):
    qc.save_statevector()
    out = {}
    for method in ("matrix_product_state", "statevector"):
        backend = AerSimulator(method=method)
        result = backend.run(qc, shots=1, fusion_enable=False, seed_simulator=77).result()
        if not result.success:
            raise RuntimeError(result.status)
        vector = np.asarray(result.get_statevector())
        # Preserve the raw norm. Rounding is for the printed numbers only.
        out[method] = np.round(np.abs(vector) ** 2, 9).tolist()
    return out


def aer_cases():
    weights = QuantumCircuit(3)
    weights.x(2)
    weights.initialize([0.8, 0, 0, 0.6j], [0, 1])

    pair = QuantumCircuit(3)
    pair.h(0)
    pair.cx(0, 2)
    spectator = pair.copy()
    spectator.initialize([0.8, 0.6], [1])

    whole = pair.copy()
    whole.save_statevector(label="before")
    whole.initialize(np.eye(8)[2], [0, 1, 2])
    return {
        "2556": squared_amplitudes(weights),
        "2557": squared_amplitudes(spectator),
        "2558": squared_amplitudes(whole),
    }


def cirq_cases():
    q0, q1 = cirq.LineQubit.range(2)

    def matrix(terms):
        return cirq.PauliSumExponential(terms, exponent=np.pi / 4).matrix()

    first = matrix(cirq.Z(q0) + 2 * cirq.Z(q1))
    reverse = matrix(2 * cirq.Z(q1) + cirq.Z(q0))
    shared = matrix(cirq.Z(q0) + 2 * cirq.Z(q0) * cirq.Z(q1))

    def plus_probability(exponent):
        gate = cirq.PhasedISwapPowGate(phase_exponent=0, global_shift=0.5, exponent=exponent)
        controlled = cirq.resolve_parameters(gate.controlled(), {"t": 1})
        psi = np.zeros(8)
        psi[[0, 4]] = 1 / np.sqrt(2)
        out = (cirq.unitary(controlled) @ psi).reshape(2, 4)
        return round(float(np.linalg.norm(out[0] + out[1]) ** 2 / 2), 9)

    z = cirq.ZPowGate(dimension=3)
    return {
        "8705": {"order_error": round(float(np.max(abs(first - reverse))), 9),
                 "shared_shape": shared.shape},
        "8706": {"symbolic": plus_probability(sympy.Symbol("t")), "numeric": plus_probability(1)},
        "8707": {"optimized": [cirq.qid_shape(z.controlled(n)) for n in (1, 2)],
                 "explicit": [cirq.qid_shape(cirq.ControlledGate(z, num_controls=n)) for n in (1, 2)]},
    }


if __name__ == "__main__":
    print(json.dumps({**qiskit_cases(), **aer_cases(), **cirq_cases()}, indent=2, allow_nan=False))
