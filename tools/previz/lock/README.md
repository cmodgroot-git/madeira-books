# Locking the Blender framing (Dec 10, 2026 test on book 22 page 7)
- passes.py <id|flat|shade>: Workbench passes from a layout .blend (per-object ID map, flat colour, studio shading).
- npr.py: Route 1, ink + wash from those passes, no AI. Composition exact; quality limited by the 3D models.
- drift.py take.jpg ...: checks each person/object's layout outline against a painted take (edge fit here vs 14 px away).
  Reliable for figures; over-strict for small things inside the net (keeper/ball false alarms on the test).
- p7_route_test.jpg: layout | route 1 | free Nano Banana style-only pass | drift check.
Finding: the AI kept the big, clear figure (João) and goal in place but enlarged and moved the three tiny, crude
stand-in fans. Framing locks only where the 3D figures are readable; small crowds need real models or masked retries.
