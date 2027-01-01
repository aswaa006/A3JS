# Mode B — Multi-View Intake, Camera Registration & Cross-View Object Identity

## 1. Multi-View Intake
- Treat all supplied photographs as observations of **ONE** physical environment.
- Preserve every original file under `references/` with a unique `imageId` (`IMG_001`, ...) and its
  user-declared viewpoint (`north`, `south`, `east`, `west`, `corner`, `closeup`).
- Run `forge/stage1_intake/probe_image.py` and `check_reference_admission.py` on every image.

## 2. Camera Registration (Mandatory Before Spatial Reconstruction)
Never assume user-supplied `North`/`South`/`East`/`West` labels establish exact camera poses.
Before finalizing cross-view object association or spatial coordinates:
1. Identify **shared visual landmarks** across overlapping photographs (wall corners, window frames,
   doorways, ceiling fixtures, distinctive furniture corners).
2. Establish the shared world coordinate system (`+Y` up, floor at `y = 0`, meters).
3. Estimate each camera's `[x, y, z]` position, look-at `target`, `fovDegrees`, `poseConfidence`,
   and `uncertainty`, while preserving `declaredViewpoint`.
4. Document viewpoint overlap pairs in `scene-analysis/camera-poses.json`.
5. Validate with `python3 forge/scene/register_cameras.py scene-analysis/camera-poses.json`.

## 3. Robust Cross-View Physical Object Identity
Consolidate observations in `scene-analysis/object-registry.json`:
- **One object across multiple views**: Merge observations into a single persistent ID (`CHAIR_001`)
  only when spatial context, registered camera geometry, distinctive details, and relative
  relationships confirm it is the same physical instance.
- **Multiple visually identical objects**: Assign distinct persistent IDs (`CHAIR_001`, `CHAIR_002`).
  They may share a `geometryFactoryRef` later, but must keep independent transforms and metadata.
- **Uncertain cases**: Never silently merge or split. Record in `unresolvedAssociations` with
  `associationStatus: "unresolved"` and inspect before generating assets.
- Validate with `python3 forge/scene/validate_scene_spec.py`.
