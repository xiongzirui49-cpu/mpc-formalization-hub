-- SPDX-License-Identifier: Apache-2.0
import Mathlib.FieldTheory.Finite.Basic

/-!
# Poinsot (1845), Article III §14: generalized Fermat theorem

Source: https://www.numdam.org/item/JMPA_1845_1_10__1_0/
Printed page 21; PDF page 22. Review status: unchecked (AI visual
cross-check completed; independent human source review pending).
Modern natural-number rendition, for N > 1. Not a claim of novelty.
Historical provenance is pending human approval; the theorem has a
kernel-checkable proof, independent of that provenance.
-/
namespace MPCStatements.Historical

theorem poinsot1845_generalized_fermat (N x : ℕ)
    (_hN : 1 < N) (hx : Nat.Coprime x N) :
    x ^ N.totient ≡ 1 [MOD N] :=
  Nat.ModEq.pow_totient hx

#print axioms poinsot1845_generalized_fermat

end MPCStatements.Historical
