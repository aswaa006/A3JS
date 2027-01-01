#!/usr/bin/env python3
"""Assemble modular Mode B architecture + object factories into an editable Three.js scene."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def assemble_scene_project(project_dir: Path, three_root: Path) -> dict:
    project_dir = project_dir.resolve()
    scene_dir = project_dir / "scene"
    scene_dir.mkdir(parents=True, exist_ok=True)

    cameras = json.loads((project_dir / "scene-analysis" / "camera-poses.json").read_text(encoding="utf-8"))
    obj_reg = json.loads((project_dir / "scene-analysis" / "object-registry.json").read_text(encoding="utf-8"))
    arch_reg = json.loads((project_dir / "scene-analysis" / "architectural-registry.json").read_text(encoding="utf-8"))
    layout = json.loads((project_dir / "scene-analysis" / "spatial-layout.json").read_text(encoding="utf-8"))
    lighting = json.loads((project_dir / "environment" / "lighting" / "environment-lighting-spec.json").read_text(encoding="utf-8"))

    placements = {p["id"]: p for p in layout.get("placements", []) if isinstance(p, dict) and "id" in p}

    # Build asset registry JSON & TS
    registry_entries = []
    imports = ["import * as THREE from 'three';", "import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';"]
    instantiations = []

    for idx, comp in enumerate(arch_reg.get("components", [])):
        aid = comp["archId"]
        factory_rel = comp.get("factoryPath", f"architecture/{aid}/createComponent.ts")
        fn_name = comp.get("factoryExport", "createArchitecturalComponent")
        var = f"arch_{idx}"
        imports.append(f"import {{ {fn_name} as create_{var} }} from '../{factory_rel}';")
        p = placements.get(aid, {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1, 1, 1]})
        instantiations.append(f"""  const {var} = create_{var}({{ castShadow: true, receiveShadow: true }});
  {var}.name = {json.dumps(aid)};
  {var}.position.set({p['position'][0]}, {p['position'][1]}, {p['position'][2]});
  {var}.rotation.set({p['rotation'][0]}, {p['rotation'][1]}, {p['rotation'][2]});
  {var}.scale.set({p['scale'][0]}, {p['scale'][1]}, {p['scale'][2]});
  archGroup.add({var});""")
        registry_entries.append({"id": aid, "kind": "architecture", "factoryPath": factory_rel, "export": fn_name})

    for idx, obj in enumerate(obj_reg.get("objects", [])):
        oid = obj["objectId"]
        factory_rel = obj.get("factoryPath", f"assets/{oid}/createModel.ts")
        fn_name = obj.get("factoryExport", "createObjectModel")
        var = f"obj_{idx}"
        imports.append(f"import {{ {fn_name} as create_{var} }} from '../{factory_rel}';")
        p = placements.get(oid, {"position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1, 1, 1]})
        instantiations.append(f"""  const {var} = create_{var}({{ castShadow: true, receiveShadow: true }});
  {var}.name = {json.dumps(oid)};
  {var}.position.set({p['position'][0]}, {p['position'][1]}, {p['position'][2]});
  {var}.rotation.set({p['rotation'][0]}, {p['rotation'][1]}, {p['rotation'][2]});
  {var}.scale.set({p['scale'][0]}, {p['scale'][1]}, {p['scale'][2]});
  assetsGroup.add({var});""")
        registry_entries.append({"id": oid, "kind": "object", "factoryPath": factory_rel, "export": fn_name, "geometryFactoryRef": obj.get("geometryFactoryRef")})

    (scene_dir / "asset-registry.ts").write_text(
        f"export const ASSET_REGISTRY = {json.dumps(registry_entries, indent=2)} as const;\n",
        encoding="utf-8",
    )
    (scene_dir / "camera-config.ts").write_text(
        f"export const CAMERA_CONFIG = {json.dumps(cameras.get('cameras', []), indent=2)};\n",
        encoding="utf-8",
    )
    (scene_dir / "spatial-layout.ts").write_text(
        f"export const SPATIAL_LAYOUT = {json.dumps(layout, indent=2)};\n",
        encoding="utf-8",
    )
    (scene_dir / "scene-config.ts").write_text(
        f"export const SCENE_CONFIG = {json.dumps({'roomId': layout.get('roomId', 'ROOM_001'), 'lighting': lighting}, indent=2)};\n",
        encoding="utf-8",
    )

    amb = lighting.get("ambient", {})
    atm = lighting.get("atmosphere", {})
    nat_lights = lighting.get("naturalLight", [])
    art_lights = lighting.get("artificialLights", [])

    light_lines = [
        f"  const hemi = new THREE.HemisphereLight({json.dumps(amb.get('skyColor', '#ffffff'))}, {json.dumps(amb.get('groundColor', '#d0d0d0'))}, {amb.get('intensity', 0.6)});",
        "  lightingGroup.add(hemi);",
    ]
    for i, nl in enumerate(nat_lights):
        pos = nl.get("position", [2.0, 2.5, 2.0])
        light_lines.append(
            f"  const nat_{i} = new THREE.DirectionalLight({json.dumps(nl.get('color', '#fffaf0'))}, {nl.get('intensity', 1.4)});\n"
            f"  nat_{i}.position.set({pos[0]}, {pos[1]}, {pos[2]});\n"
            f"  nat_{i}.castShadow = true;\n"
            f"  nat_{i}.shadow.mapSize.set(2048, 2048);\n"
            f"  nat_{i}.shadow.camera.near = 0.5;\n"
            f"  nat_{i}.shadow.camera.far = 12;\n"
            f"  nat_{i}.shadow.camera.left = -3.5;\n"
            f"  nat_{i}.shadow.camera.right = 3.5;\n"
            f"  nat_{i}.shadow.camera.top = 3.5;\n"
            f"  nat_{i}.shadow.camera.bottom = -3.5;\n"
            f"  nat_{i}.shadow.bias = -0.0004;\n"
            f"  nat_{i}.shadow.normalBias = 0.02;\n"
            f"  lightingGroup.add(nat_{i});"
        )
    for i, al in enumerate(art_lights):
        pos = al.get("position", [0.0, 2.5, 0.0])
        light_lines.append(
            f"  const art_{i} = new THREE.PointLight({json.dumps(al.get('color', '#fff1e0'))}, {al.get('intensity', 1.0)}, {al.get('distance', 8.0)});\n"
            f"  art_{i}.position.set({pos[0]}, {pos[1]}, {pos[2]});\n"
            f"  lightingGroup.add(art_{i});"
        )

    assembly_ts = f"""{chr(10).join(imports)}
import {{ SCENE_CONFIG }} from './scene-config.ts';

export function createAssembledScene(renderer?: THREE.WebGLRenderer): {{
  scene: THREE.Scene;
  architecture: THREE.Group;
  assets: THREE.Group;
  lighting: THREE.Group;
}} {{
  const scene = new THREE.Scene();
  scene.name = SCENE_CONFIG.roomId;
  scene.background = new THREE.Color(0xf4f4f4);

  if (renderer) {{
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = {atm.get('exposure', 0.88)};
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = {atm.get('environmentIntensity', 0.22)};
  }}

  const archGroup = new THREE.Group();
  archGroup.name = 'ARCHITECTURE';
  scene.add(archGroup);

  const assetsGroup = new THREE.Group();
  assetsGroup.name = 'ASSETS';
  scene.add(assetsGroup);

  const lightingGroup = new THREE.Group();
  lightingGroup.name = 'ENVIRONMENT_LIGHTING';
  scene.add(lightingGroup);

{chr(10).join(instantiations)}

{chr(10).join(light_lines)}

  return {{ scene, architecture: archGroup, assets: assetsGroup, lighting: lightingGroup }};
}}
"""
    (scene_dir / "scene-assembly.ts").write_text(assembly_ts, encoding="utf-8")

    # Also write multi-view Playwright renderer
    render_mjs = f"""import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {{ stripTypeScriptTypes }} from 'node:module';
import {{ chromium }} from 'playwright-core';

const PROJECT_DIR = {json.dumps(str(project_dir))};
const THREE_ROOT = {json.dumps(str(three_root.resolve()))};
const CAMERAS = JSON.parse(fs.readFileSync(path.join(PROJECT_DIR, 'scene-analysis/camera-poses.json'), 'utf8')).cameras;
const FINAL_DIR = path.join(PROJECT_DIR, 'final-renders');
fs.mkdirSync(FINAL_DIR, {{ recursive: true }});

const html = `<!doctype html><html><body style="margin:0;overflow:hidden;">
<script type="importmap">{{"imports":{{"three":"/three/build/three.module.js","three/examples/jsm/":"/three/examples/jsm/"}}}}</script>
<script type="module">
import * as THREE from 'three';
import {{ createAssembledScene }} from '/project/scene/scene-assembly.ts';

const renderer = new THREE.WebGLRenderer({{ antialias: true, preserveDrawingBuffer: true }});
renderer.setSize(960, 720);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

const {{ scene }} = createAssembledScene(renderer);
const camera = new THREE.PerspectiveCamera(50, 960 / 720, 0.05, 50);

window.__RENDER_CAM__ = (cam) => {{
  camera.fov = cam.fovDegrees || 50;
  camera.position.set(...cam.position);
  camera.lookAt(...cam.target);
  camera.updateProjectionMatrix();
  renderer.render(scene, camera);
  return {{ triangles: renderer.info.render.triangles, calls: renderer.info.render.calls }};
}};
window.__READY__ = true;
</script></body></html>`;

const server = http.createServer((req, res) => {{
  const cleanUrl = (req.url || '/').split('?')[0];
  if (cleanUrl === '/') {{
    res.writeHead(200, {{ 'Content-Type': 'text/html; charset=utf-8' }});
    res.end(html);
    return;
  }}
  if (cleanUrl.startsWith('/three/')) {{
    const fp = path.join(THREE_ROOT, cleanUrl.slice('/three/'.length));
    if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {{
      res.writeHead(200, {{ 'Content-Type': 'application/javascript; charset=utf-8' }});
      res.end(fs.readFileSync(fp));
      return;
    }}
  }}
  if (cleanUrl.startsWith('/project/')) {{
    const fp = path.join(PROJECT_DIR, cleanUrl.slice('/project/'.length));
    if (fs.existsSync(fp) && fs.statSync(fp).isFile()) {{
      const raw = fs.readFileSync(fp, 'utf8');
      const code = fp.endsWith('.ts') ? stripTypeScriptTypes(raw, {{ mode: 'strip' }}) : raw;
      res.writeHead(200, {{ 'Content-Type': 'application/javascript; charset=utf-8' }});
      res.end(code);
      return;
    }}
  }}
  res.writeHead(404);
  res.end('Not found');
}});

await new Promise((r) => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({{ headless: true }});
const page = await browser.newPage({{ viewport: {{ width: 960, height: 720 }} }});
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
await page.goto(`http://127.0.0.1:${{server.address().port}}/`, {{ waitUntil: 'domcontentloaded' }});
await page.waitForFunction(() => Boolean(window.__READY__));

for (const cam of CAMERAS) {{
  const stats = await page.evaluate((c) => window.__RENDER_CAM__(c), cam);
  const out = path.join(FINAL_DIR, `${{cam.declaredViewpoint}}-view.png`);
  await page.screenshot({{ path: out }});
  console.log('Rendered', cam.declaredViewpoint, stats, '->', out);
}}
await browser.close();
server.close();
if (errors.length) {{ console.error(errors); process.exit(1); }}
"""
    (scene_dir / "render_scene.mjs").write_text(render_mjs, encoding="utf-8")

    return {"ok": True, "assembledComponents": len(registry_entries), "sceneDir": str(scene_dir)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble modular Mode B scene TypeScript & Playwright renderer.")
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--three-root", type=Path, default=Path(__file__).resolve().parents[2] / "node_modules" / "three")
    args = parser.parse_args(argv)
    res = assemble_scene_project(args.project_dir, args.three_root)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
