import GraphMetricsTest

open GraphMetrics

-- Evaluated by `lake env lean`; no executable link is needed.
#eval triangleU.edgeCount
#eval triangleU.degree 0
#eval triangleU.totalDegree
#eval triangleU.avgDegree
#eval triangleU.density
#eval triangleD.reciprocity
#eval pathD.reciprocity
