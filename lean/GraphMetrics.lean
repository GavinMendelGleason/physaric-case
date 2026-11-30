import Mathlib

/-!
# Graph measures for the Enron communication case

These definitions mirror the measures in `src/argus_case/topology.py`.
The formal graph is a finite simple undirected graph, plus a finite directed
graph for reciprocity.  The empirical Python code is the instrument; this
module states the shared vocabulary and proves the basic invariants that keep
the measurements meaningful.
-/

namespace GraphMetrics

open Finset

universe u

/-- A finite simple undirected graph: no loops, symmetric edge set. -/
structure UGraph (V : Type u) [DecidableEq V] where
  edges : Finset (V × V)
  symm : ∀ {u v : V}, (u, v) ∈ edges ↔ (v, u) ∈ edges
  loopless : ∀ v : V, (v, v) ∉ edges

/-- A finite directed graph; loops are allowed here and removed by the caller. -/
structure DGraph (V : Type u) [DecidableEq V] where
  arcs : Finset (V × V)

variable {V : Type u} [DecidableEq V]

namespace UGraph

variable [Fintype V]

/-- Number of undirected edges, counted once. The edge set stores both
orientations, so the undirected count is half its cardinality. -/
def edgeCount (g : UGraph V) : Nat := g.edges.card / 2

/-- The neighbours of `v` are the targets of its outgoing arcs. -/
def neighbors (g : UGraph V) (v : V) : Finset V :=
  Finset.univ.filter (fun u => (v, u) ∈ g.edges)

/-- Degree of `v`: the number of its distinct neighbours. -/
def degree (g : UGraph V) (v : V) : Nat := (g.neighbors v).card

/-- Sum of degrees over all vertices. -/
def totalDegree (g : UGraph V) : Nat := ∑ v, g.degree v

/-- Average degree, as a rational. -/
def avgDegree [Nonempty V] (g : UGraph V) : Rat :=
  (g.totalDegree : Rat) / (Fintype.card V : Rat)

/-- Density of a simple graph, with the usual convention for `|V| < 2`. -/
def density (g : UGraph V) : Rat :=
  if 2 ≤ Fintype.card V then
    (g.edgeCount : Rat) / ((Fintype.card V * (Fintype.card V - 1) / 2 : Nat) : Rat)
  else
    0

/-- The neighbour set is contained in the vertices other than `v`. -/
theorem neighbors_subset_erase (g : UGraph V) (v : V) :
    g.neighbors v ⊆ Finset.univ.erase v := by
  intro u hu
  simp only [neighbors, mem_filter, mem_univ, true_and] at hu
  simp only [mem_erase, mem_univ]
  constructor
  · intro h
    subst u
    exact g.loopless v hu
  · trivial

/-- Every degree is at most `|V| - 1`. -/
theorem degree_le_pred [Nonempty V] (g : UGraph V) (v : V) :
    g.degree v ≤ Fintype.card V - 1 := by
  unfold degree
  calc
    (g.neighbors v).card ≤ (Finset.univ.erase v).card :=
      card_le_card (neighbors_subset_erase g v)
    _ = Fintype.card V - 1 := by simp

/-- A simple graph has at most `|V|²` ordered edge slots. -/
theorem edgeCount_le_square (g : UGraph V) :
    g.edgeCount ≤ Fintype.card V * Fintype.card V := by
  unfold edgeCount
  have hcard : g.edges.card ≤ Fintype.card V * Fintype.card V := by
    calc
      g.edges.card ≤ (Finset.univ.product Finset.univ).card := by
        apply card_le_card
        intro e _
        simp
      _ = Fintype.card V * Fintype.card V := by simp
  exact le_trans (Nat.div_le_self g.edges.card 2) hcard

/-- Average degree is nonnegative. -/
theorem avgDegree_nonneg [Nonempty V] (g : UGraph V) : 0 ≤ g.avgDegree := by
  unfold avgDegree
  apply div_nonneg
  · exact_mod_cast Nat.zero_le g.totalDegree
  · exact_mod_cast Nat.zero_le (Fintype.card V)

/-- Density is nonnegative. -/
theorem density_nonneg (g : UGraph V) : 0 ≤ g.density := by
  unfold density
  split
  · apply div_nonneg
    · exact_mod_cast Nat.zero_le g.edgeCount
    · exact_mod_cast Nat.zero_le _
  · norm_num

end UGraph

namespace DGraph

variable [Fintype V]

/-- Arcs whose reverse is also present. -/
def reciprocalArcs (g : DGraph V) : Finset (V × V) :=
  g.arcs.filter (fun e => (e.2, e.1) ∈ g.arcs)

/-- Share of directed arcs that are reciprocated. -/
def reciprocity (g : DGraph V) : Rat :=
  if g.arcs.card = 0 then
    0
  else
    (g.reciprocalArcs.card : Rat) / (g.arcs.card : Rat)

/-- Reciprocal arcs are a subset of all arcs. -/
theorem reciprocalArcs_subset (g : DGraph V) :
    g.reciprocalArcs ⊆ g.arcs := by
  intro e he
  exact (mem_filter.mp he).1

/-- Reciprocity is at most one. -/
theorem reciprocity_le_one (g : DGraph V) : g.reciprocity ≤ 1 := by
  unfold reciprocity
  by_cases h : g.arcs.card = 0
  · simp [h]
  · have hpos : (0 : Rat) < (g.arcs.card : Rat) := by
      exact_mod_cast Nat.pos_of_ne_zero h
    have hle : g.reciprocalArcs.card ≤ g.arcs.card :=
      card_le_card (reciprocalArcs_subset g)
    simp only [h, ↓reduceIte]
    rw [div_le_one hpos]
    exact_mod_cast hle

/-- Reciprocity is nonnegative. -/
theorem reciprocity_nonneg (g : DGraph V) : 0 ≤ g.reciprocity := by
  unfold reciprocity
  split
  · norm_num
  · apply div_nonneg
    · exact_mod_cast Nat.zero_le g.reciprocalArcs.card
    · exact_mod_cast Nat.zero_le g.arcs.card

end DGraph

end GraphMetrics
