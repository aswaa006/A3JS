# Migration Report — Shared Core + Isolated Workspaces

## 1. What Was Migrated

| Previous Path | New Path | Notes |
|---|---|---|
| `work/room-mode-b/` | `workspaces/aswath/projects/my-house/rooms/living-room/` | Living room / Hall (`ROOM_001`) |
| `work/bedroom-mode-b/` | `workspaces/aswath/projects/my-house/rooms/bedroom/` | Bedroom (`BEDROOM_001`) |
| `work/kitchen-mode-b/` | `workspaces/aswath/projects/my-house/rooms/kitchen/` | Kitchen (`KITCHEN_001`) |
| `work/next-room-mode-b/` | `workspaces/aswath/projects/my-house/rooms/next-room/` | Computer / Next Room (`NEXT_ROOM_001`) |
| `work/utility-room-mode-b/` | `workspaces/aswath/projects/my-house/rooms/utility-room/` | Utility Corridor (`UTILITY_ROOM_001`) |
| `work/bathroom-mode-b/` | `workspaces/aswath/projects/my-house/rooms/bathroom/` | Bathing Bathroom (`BATHROOM_001`) |
| `work/toilet-room-mode-b/` | `workspaces/aswath/projects/my-house/rooms/toilet/` | Toilet Room (`TOILET_ROOM_001`) |
| `work/room-mode-b/scene/combined-house-assembly.ts` | `workspaces/aswath/projects/my-house/scene/house-assembly.ts` | Unified 7-room assembly |
| `work/room-mode-b/scene/saved-edits.json` | `workspaces/aswath/projects/my-house/scene/saved-edits.json` | Preserved user edits |
| `work/room-mode-b/scene/preview-server.mjs` | `runtime/server/preview-server.mjs` | Shared multi-project server |
| `work/room-mode-b/scene/characterController.ts` | `runtime/character-controller/characterController.ts` | Shared GTA-style controller |
| `work/chair-test-run/` | `workspaces/aswath/projects/chair-test-run/` | Mode A chair test |
| `work/character-mode-a/` | `workspaces/aswath/projects/character-mode-a/` | Mode A character |

## 2. Backward Compatibility & Reversibility

- `forge/` and `SKILL.md` remain at their canonical root locations so all existing `forge/tests/` and `SKILL.md` references continue to work unchanged.
- All 7 rooms, 130 catalog items, character controller, and `saved-edits.json` were verified in headless Chrome via `runtime/server/preview-server.mjs --owner aswath --project my-house` with zero page errors before removing the redundant `work/` copies.
