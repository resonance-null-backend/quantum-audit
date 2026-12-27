// CPU replay for the three Aer issues. Compile against the specified Aer source.
// No simulator implementation is vendored here.
#include <algorithm>
#include <climits>
#include <cmath>
#include <complex>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <utility>

#include "framework/rng.hpp"
#include "framework/linalg/matrix_utils/matrix_defs.hpp"
#include "matrix_product_state_internal.cpp"

using namespace AER;
using namespace AER::MatrixProductState;

enum class Start { x2, bell02, undone02, bell01 };

// Compare projectors, so a change of global phase is harmless. Do not normalize
// the measured state: a norm error is itself one of the tested failures.
template <typename State>
bool differs(const State &out, const cvector_t &ref) {
    if (out.size() != ref.size()) return true;
    for (size_t i = 0; i < ref.size(); ++i) {
        for (size_t j = 0; j < ref.size(); ++j) {
            double e = std::abs(out[i] * std::conj(out[j]) - ref[i] * std::conj(ref[j]));
            if (!std::isfinite(e) || e > 1e-9) return true;
        }
    }
    return false;
}

int main() {
    std::map<std::string, std::pair<int, int>> counts;
    std::mt19937 gen(729);
    std::normal_distribution<double> gaussian;
    for (bool lapack : {false, true}) {
        for (auto direction : {MPS_swap_direction::SWAP_LEFT, MPS_swap_direction::SWAP_RIGHT}) {
            MPS::set_mps_lapack_svd(lapack);
            MPS::set_mps_swap_direction(direction);
            for (int seed = 0; seed < 8; ++seed) {
                auto run = [&](const std::string &name, const reg_t &ids,
                               const cvector_t &v, const cvector_t &ref, Start start) {
                    RngEngine rnd(seed);
                    MPS m;
                    m.set_max_bond_dimension(64);
                    m.set_truncation_threshold(1e-16);
                    m.initialize(3);
                    if (start == Start::x2) {
                        m.apply_x(2);
                    } else {
                        m.apply_h(0);
                        m.apply_cnot(0, start == Start::bell01 ? 1 : 2);
                        if (start == Start::undone02) m.apply_cnot(0, 2);
                    }
                    m.apply_initialize(ids, v, rnd);
                    auto &row = counts[name];
                    row.first += differs(m.full_statevector(), ref);
                    ++row.second;
                };

                // Prepare a pair with unequal, equal, or trivial Schmidt weights.
                for (double p : {0.8, 0.5, 0.2, 1.0}) {
                    double u = std::sqrt(p), w = std::sqrt(1 - p);
                    run(p == 1 ? "controlProduct" : "weights", {0, 1},
                        {u, 0., 0., w}, {0., 0., 0., 0., u, 0., 0., w}, Start::x2);
                }

                // Preserve a disjoint Bell pair.
                double a = 0.8 / std::sqrt(2.), b = 0.6 / std::sqrt(2.);
                run("spectator", {1}, {0.8, 0.6}, {a, 0., b, 0., 0., a, 0., b}, Start::bell02);
                run("controlAdjacent", {2}, {0.8, 0.6}, {a, 0., 0., a, b, 0., 0., b}, Start::bell01);

                // All six wire orders. Scatter each amplitude by logical bit index.
                reg_t ids{0, 1, 2};
                do {
                    cvector_t v(8), ref(8);
                    double norm = 0;
                    for (auto &z : v) {
                        z = {gaussian(gen), gaussian(gen)};
                        norm += std::norm(z);
                    }
                    for (int i = 0; i < 8; ++i) {
                        int index = 0;
                        for (int j = 0; j < 3; ++j) index |= ((i >> j) & 1) << ids[j];
                        v[i] /= std::sqrt(norm);
                        ref[index] = v[i];
                    }
                    run("full", ids, v, ref, Start::bell02);
                    run("fullTwice", ids, v, ref, Start::undone02);
                    run("controlSorted", ids, v, ref, Start::bell01);
                } while (std::next_permutation(ids.begin(), ids.end()));
            }
        }
    }
    for (const auto &[name, result] : counts) {
        std::cout << name << ' ' << result.first << '/' << result.second << '\n';
    }
}
