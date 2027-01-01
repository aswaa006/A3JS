# Mode B — Environment Lighting, Spatial Consistency & Multi-View Verification

## 1. Shared World Coordinate System
- `+Y` is up, `y = 0` is the floor plane, units are meters.
- All architectural elements and physical objects live in `scene-analysis/spatial-layout.json`
  with explicit `[x, y, z]` position, `[rx, ry, rz]` rotation, and `[sx, sy, sz]` scale.
- Never fabricate metric precision: unmeasured dimensions must be flagged `estimated: true`.

## 2. Geometry-Aware Spatial Validation
Run `python3 forge/scene/validate_spatial.py scene-analysis/spatial-layout.json`.
Every check is classified into:
- `confirmed-intersection` (hard fail — must be fixed before completion)
- `possible-intersection` (requires targeted visual inspection)
- `intended-overlap` (valid functional arrangement, e.g., chair under desk, rug under table)
- `uncertain-contact` (flagged when floor/surface contact is occluded in reference photos)

## 3. Environment Lighting (`EnvironmentLightingSpec`)
Author `environment/lighting/environment-lighting-spec.json` and validate with
`python3 forge/scene/validate_lighting.py`:
- Distinguish **observed** light sources (windows, ceiling fixtures, lamps) from **inferred** fill.
- Specify natural light direction/intensity/color, artificial fixtures, shadow softness/intensity,
  room-wide ambient fill, ACESFilmic exposure, and overall atmosphere.
- Review lighting independently against reference photos (brightness distribution, shadow placement,
  material response) and refine without breaking geometry.

## 4. Multi-View Verification & Selective Refinement
1. Assemble with `python3 forge/scene/assemble_scene.py <project-dir>`.
2. Render all registered viewpoints (`node scene/render_scene.mjs`).
3. Compare every rendered viewpoint against its reference photograph (`north`, `south`, `east`, `west`).
4. When an error is found, determine whether it is geometry, material, camera, lighting, or placement,
   run `python3 forge/scene/asset_manager.py impact <project-dir> <id>`, refine only the affected
   component, and re-verify all affected viewpoints so fixing one angle never breaks another.
