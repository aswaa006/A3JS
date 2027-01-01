# Legacy `work/` Directory Audit

Audit of all 9 directories inside `work/` prior to retiring `work/` and extracting reusable procedural Three.js components into the central `components/` library.

## 1. Project-Level Inventory

| Legacy Folder | Mode | Purpose | Current Workspace Equivalent | Migration Decision |
|---|---|---|---|---|
| `work/room-mode-b/` | Mode B + House Hub | Living room (`ROOM_001`), 14 arch, 19 assets, legacy `preview-server.mjs` | `workspaces/aswath/projects/my-house/rooms/living-room/` | Extract reusable furniture/electronics/fan/character to `components/`; retire `work/` |
| `work/bedroom-mode-b/` | Mode B | Bedroom (`BEDROOM_001`), 9 arch, 14 assets | `workspaces/aswath/projects/my-house/rooms/bedroom/` | Extract bed, mattress, wardrobe, dressing table, AC unit to `components/` |
| `work/kitchen-mode-b/` | Mode B | Kitchen (`KITCHEN_001`), 10 arch, 12 assets | `workspaces/aswath/projects/my-house/rooms/kitchen/` | Extract stove, sink, water purifier, LPG cylinder, mixer, cooker to `components/` |
| `work/next-room-mode-b/` | Mode B | Computer room (`NEXT_ROOM_001`), 6 arch, 8 assets | `workspaces/aswath/projects/my-house/rooms/next-room/` | Extract refrigerator, metal cupboard, wooden desk, CRT TV to `components/` |
| `work/utility-room-mode-b/` | Mode B | Utility corridor (`UTILITY_ROOM_001`), 7 arch, 6 assets | `workspaces/aswath/projects/my-house/rooms/utility-room/` | Extract washing machine, washbasin, mirror shelf to `components/` |
| `work/bathroom-mode-b/` | Mode B | Bathing bathroom (`BATHROOM_001`), 6 arch, 6 assets | `workspaces/aswath/projects/my-house/rooms/bathroom/` | Extract geyser, water taps, corner shelves, bucket/mug to `components/` |
| `work/toilet-room-mode-b/` | Mode B | Toilet room (`TOILET_ROOM_001`), 7 arch, 6 assets | `workspaces/aswath/projects/my-house/rooms/toilet/` | Extract Indian squat toilet, tap, buckets to `components/` |
| `work/chair-test-run/` | Mode A | Standalone chair test | `archive/local-projects/aswath/chair-test-run/` | Already archived; procedural chair covered in `components/furniture/chairs/` |
| `work/character-mode-a/` | Mode A | Standalone character (`CHARACTER_001`) | `archive/local-projects/aswath/character-mode-a/` | Extract reusable procedural character + `characterAnimator.ts` to `components/characters/` |

## 2. Reusable Components vs. Project-Specific / Non-Migrated Items

### Extracted to `components/`
- **Furniture**: `plastic-chair` (`CHAIR_PLASTIC_001`), `coffee-table` (`COFFEE_TABLE_001`), `laptop-table` (`LAPTOP_TABLE_001`), `tv-stand` (`TV_STAND_001`), `wooden-desk` (`WOODEN_DESK_001`), `metal-rack` (`RACK_001`), `bed-frame` (`BED_FRAME_001`), `wardrobe` (`WARDROBE_001`), `dressing-table` (`DRESSING_TABLE_001`), `metal-cupboard` (`METAL_CUPBOARD_001`).
- **Appliances & Electronics**: `ceiling-fan` (`CEILING_FAN_001`), `crt-tv` (`TV_CRT_001`), `laptop` (`LAPTOP_001`), `ac-unit` (`AC_UNIT_001`), `refrigerator` (`REFRIGERATOR_001`), `washing-machine` (`WASHING_MACHINE_001`), `water-purifier` (`WATER_PURIFIER_001`), `gas-stove` (`STOVE_001`), `geyser` (`GEYSER_001`).
- **Bathroom & Kitchen**: `squat-toilet` (`SQUAT_TOILET_001`), `wall-washbasin` (`WASHBASIN_001`), `chrome-water-taps` (`WATER_TAPS_001`), `kitchen-sink` (`SINK_001`), `lpg-cylinder` (`LPG_CYLINDER_001`), `pressure-cooker` (`PRESSURE_COOKER_001`).
- **Lighting & Decor**: `wall-bulb-light` (`BATH_LIGHT_001`), `wall-clock` (`CLOCK_001`), `mirror-shelf` (`MIRROR_SHELF_001`).
- **Characters**: `human-character-rigged` (`CHARACTER_001` + `characterAnimator.ts`).
- **Architecture**: `terrazzo-floor-tile` (`TERRAZZO_FLOOR_TILE_001`), `green-paneled-door` (`UTILITY_DOOR_001`).

### Not Migrated (Kept Project-Specific Inside `workspaces/aswath/projects/my-house/`)
- Room-specific enclosing walls (`WALL_*`, `BED_WALL_*`, `KITCHEN_WALL_*`, `NEXT_WALL_*`, `UTILITY_WALL_*`, `BATH_WALL_*`, `TOILET_WALL_*`) and custom room-fitted floors/ceilings (`FLOOR_001`, `CEILING_001`, `TOILET_PLATFORM_001`): their exact dimensions and doorway cutouts are coupled to the `my-house` geometry.
- Room-specific `environment/materials/pbrMaterials.ts` files that use `import` aliases or room-specific tile repeat factors (kept intact inside `my-house`; shared components use self-contained Three.js materials).
- `work/*/references/`, `renders/`, `final-renders/`, and `reports/`: private reference images and tuning renders stay in `my-house` / `archive/` (Git-ignored).
