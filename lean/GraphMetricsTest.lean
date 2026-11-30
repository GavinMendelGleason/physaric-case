import GraphMetrics

open GraphMetrics

/-- The example graph is a triangle. -/
def triangleU : UGraph (Fin 3) where
  edges := {((0 : Fin 3), (1 : Fin 3)), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)}
  symm := by decide
  loopless := by decide

def triangleD : DGraph (Fin 3) where
  arcs := {((0 : Fin 3), (1 : Fin 3)), (1, 0), (0, 2), (2, 0), (1, 2), (2, 1)}

def pathD : DGraph (Fin 3) where
  arcs := {((0 : Fin 3), (1 : Fin 3)), (1, 2)}

example : triangleU.edgeCount = 3 := by decide
example : triangleU.degree 0 = 2 := by decide
example : triangleU.totalDegree = 6 := by decide
example : triangleU.avgDegree = 2 := by native_decide
example : triangleU.density = 1 := by native_decide
example : triangleD.reciprocity = 1 := by native_decide
example : pathD.reciprocity = 0 := by native_decide
example (g : UGraph (Fin 3)) (v : Fin 3) : g.degree v ≤ 2 := by
  simpa using UGraph.degree_le_pred g v
example (g : DGraph (Fin 3)) : g.reciprocity ≤ 1 := DGraph.reciprocity_le_one g
example (g : DGraph (Fin 3)) : 0 ≤ g.reciprocity := DGraph.reciprocity_nonneg g
