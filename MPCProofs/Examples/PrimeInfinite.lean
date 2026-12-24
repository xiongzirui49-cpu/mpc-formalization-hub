-- SPDX-License-Identifier: Apache-2.0
import Mathlib.Data.Nat.Prime.Infinite

/-!
# Euclid's Theorem: Infinitude of Primes (Verified Example)

* **Source**: Euclid, *Elements*, Book IX, Proposition 20 (~300 BCE, public domain)
* **Zone**: `MPCProofs` (machine-checked, zero `sorry`, standard axioms only)
* **Review status**: `verified`
-/

namespace MPCProofs.Examples

theorem infinite_primes (n : ℕ) : ∃ p, n ≤ p ∧ Nat.Prime p :=
  Nat.exists_infinite_primes n

end MPCProofs.Examples