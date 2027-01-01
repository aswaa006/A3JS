# IMG2THREEJS — Complete Ecosystem Architecture, Business Logic & Implementation Roadmap

**Status**: Architecture Specification & Milestone 1 Foundation  
**Scope**: Scaling `img2threejs` from a local single-developer procedural Three.js engine into a multi-repository, community-driven 3D creation platform for 50+ developers.

---

## 1. Current Repository Audit (Implemented vs. Missing)

### Already Implemented in `img2threejs` (This Repository)
- **Mode A Object & Character Generation**: `SKILL.md`, `modes/mode-a/SKILL.md`, `forge/` (`state.py`, `next.py`, `stage1_intake/`, `stage2_spec/`, `stage3_build/`, `stage4_review/`, `stage6_compose/`), `grimoire/`.
- **Mode B Multi-View Scene & Room Generation**: `docs/SCENE_MODE.md`, `modes/mode-b/SKILL.md`, `forge/scene/`, `SceneSculptSpec`, `ObjectRegistry`, `ArchitecturalRegistry`, `EnvironmentLightingSpec`.
- **Workspace Isolation Tooling**: `scripts/workspace-init/create_workspace.py`, `create_project.py`, `workspace_paths.py`, `AGENTS.md` automatic initialization rules, and `tests/workspace-isolation/test_workspace_isolation.py`.
- **Central Component Library Foundation**: `components/` with 30 validated procedural Three.js TypeScript components (`components/registry.json`), shared material utilities (`components/_shared/materials.ts`), validator (`scripts/components/validate_registry.py`), and `tests/components/test_component_registry.py`.
- **Shared Local Preview & Playable Runtime**: `runtime/server/preview-server.mjs` (`--owner <id> --project <name>`) and `runtime/character-controller/characterController.ts`.
- **Reference 7-Room House**: `workspaces/aswath/projects/my-house/` (Git-ignored personal workspace).
- **ChatGPT Prompt Generation**: `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` and `.agents/skills/chatgpt-prompt-generator/`.

### Missing (Required for Multi-Developer Ecosystem & Public Platform)
- **Physical 3-Repository Split**: `img2threejs-components` and `img2threejs-platform` do not exist yet; `components/` currently lives inside this engine repository.
- **Component Submission Manifest & Discovery CLI**: A formal `component.manifest.json` contract for project-local reusable components and a deterministic CLI search tool (`scripts/components/discover_components.py`) — *added in Milestone 1*.
- **GitHub App & Webhook Automation**: No GitHub App OAuth/installation flow, webhook receiver, or automated PR creation for component submissions.
- **Isolated Build & Validation Worker**: No cloud/sandboxed worker to compile untrusted TypeScript projects, run headless Three.js/Playwright renders, or generate static preview bundles for public viewing.
- **Database & Public Platform (`img2threejs-platform`)**: No Supabase/PostgreSQL schema, RLS policies, Next.js gallery/explore frontend, or read-only Three.js public viewer routes.

---

## 2. Three-Repository Architecture & Responsibilities

| Repository | Owner / Governance | Contents | Consumers |
|---|---|---|---|
| **`img2threejs-skill`** *(this repo)* | Maintainer-controlled (branch-protected `main`) | `forge/`, `grimoire/`, `modes/`, `.agents/skills/`, `runtime/server/`, `runtime/character-controller/`, `scripts/workspace-init/`, `scripts/components/`, `AGENTS.md`, `SKILL.md` | Developers clone/fork to run Antigravity locally; platform CI pins tagged releases |
| **`img2threejs-components`** | Maintainer-reviewed PRs (community-contributed) | Official reusable procedural Three.js components (`furniture/`, `appliances/`, `architecture/`, etc.), `_shared/materials.ts`, `registry.json`, `manifest.schema.json`, CI validation workflows | Developers pull/sync into local workspace or install as submodule/package; Platform indexes `registry.json` |
| **`img2threejs-platform`** | Platform engineering team | Next.js App Router frontend, Supabase Auth + PostgreSQL migrations, GitHub App webhook handlers, build/publish job orchestrator, public read-only Three.js viewer (`/explore/[id]`, `/creator/[id]`) | Public visitors (view-only), creators (dashboard, publish, component submission status) |

**Boundary Rule**: Personal developer projects (`workspaces/<owner>/projects/<project>/`) NEVER live in `img2threejs-skill` or `img2threejs-components` remotes. Each developer stores their own projects in their **personal GitHub repository** (e.g., `github.com/<dev>/my-img2threejs-house`), while `.gitignore` excludes `/workspaces/*/` in `img2threejs-skill`.

---

## 3. End-to-End Ecosystem Data Flow

```mermaid
flowchart LR
    Dev["Developer + Antigravity IDE"] -->|1. Clone/Pull| SkillRepo["img2threejs-skill (Core Engine)"]
    Dev -->|2. Sync/Reuse| CompRepo["img2threejs-components (Official Library)"]
    Dev -->|3. Push Project + component.manifest.json| DevRepo["Developer Personal GitHub Repo"]
    DevRepo -->|4. GitHub App Webhook| PlatformAPI["img2threejs-platform API"]
    PlatformAPI -->|5. Enqueue Job| Worker["Isolated Build & Render Worker"]
    Worker -->|6a. Compile & Bundle Read-Only Scene| Storage["Object Storage / CDN"]
    Worker -->|6b. Validate Component & Open PR| CompRepo
    PlatformAPI -->|7. Store Metadata & Status| DB["Supabase PostgreSQL"]
    Maintainer["Maintainer"] -->|8. Review & Merge PR| CompRepo
    Visitor["Public Visitor"] -->|9. View Published House| Vercel["Vercel Next.js Viewer"]
    Vercel --> DB
    Vercel --> Storage
```

---

## 4. Developer Onboarding Workflow (50+ Developers)

1. **Local Setup (5 minutes)**:
   - Developer clones `img2threejs-skill` and runs `npm install`.
   - Developer links or syncs `img2threejs-components` into `components/` (or via git submodule / sync script).
   - Developer opens `img2threejs-skill` in Antigravity and states their workspace owner slug (e.g. `developer-02`). Antigravity automatically runs `create_workspace.py` and `create_project.py`.
2. **Creation**:
   - Developer attaches reference photos (optionally using `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` first) and runs Mode A or Mode B in Antigravity.
   - Before generating objects, Antigravity queries `discover_components.py` to reuse existing official components.
   - Developer previews locally via `node runtime/server/preview-server.mjs --owner <owner> --project <project>`.
3. **Personal Version Control**:
   - Inside `workspaces/<owner>/projects/<project>/`, the developer initializes their own private or public GitHub repository (`git init && git remote add origin ...`).
4. **Platform Connection**:
   - Developer signs into `img2threejs-platform` via GitHub OAuth and installs the **img2threejs GitHub App** on their chosen project repository (least-privilege access: only selected repos).
   - Platform registers the project, listens for pushes, builds a read-only public preview when the developer clicks **Publish**, and auto-detects any new `component.manifest.json` submissions.

---

## 5. GitHub App Integration Design

- **Why a GitHub App (instead of Personal Access Tokens)**:
  - Scoped to **only the repositories the developer explicitly selects** during installation.
  - Short-lived installation access tokens (1 hour expiry), zero long-lived user PATs stored.
  - Native webhook verification (`X-Hub-Signature-256` HMAC-SHA256).
- **Minimum Required Permissions**:
  - **Repository Contents**: `Read` on developer project repos (to fetch code & manifests for builds); `Read & Write` *only* on `img2threejs-components` (installed by org maintainers to open automated contribution PRs).
  - **Pull Requests**: `Read & Write` on `img2threejs-components` (to open/update component submission PRs).
  - **Metadata**: `Read` (mandatory).
- **Webhook Events Subscribed**:
  - `push` (detects project updates and new/updated `component.manifest.json` files).
  - `installation` / `installation_repositories` (syncs connected repos to `repositories` table).
  - `pull_request` (on `img2threejs-components` to update `component_submissions` status when merged/closed).

---

## 6. Component Detection, Submission, Validation & Approval Pipeline

1. **Standardized Project-Local Manifest (`component.manifest.json`)**:
   - Conforms to `components/manifest.schema.json`.
   - Placed alongside any reusable component in a developer's repo (e.g., `components/wooden-study-desk/component.manifest.json`).
   - Required fields: `id` (kebab-case slug), `name`, `category`, `description`, `entrypoint` (e.g. `index.ts`), `factory` (exported function name), `version`, `author` (`github_username`), `submit_to_official` (`boolean`), `license` (`MIT` or `Apache-2.0`).
2. **Automatic Webhook Detection**:
   - On `push`, the platform inspects `commits[].added` and `commits[].modified` for `**/component.manifest.json`.
   - Only manifests with `"submit_to_official": true` trigger a submission job; private/draft components are ignored.
3. **Isolated Sandbox Validation (Zero-Trust)**:
   - Worker fetches *only* the component directory and runs in an ephemeral, network-isolated container (`--network=none`, CPU/memory/time caps):
     - Schema validation against `manifest.schema.json`.
     - Static security scan: forbid `fetch`, `XMLHttpRequest`, `eval`, `Function`, `fs`, `child_process`, external URLs, or `../` path traversal outside `_shared/`.
     - TypeScript compile check (`tsc --noEmit`) against pinned `three` types.
     - Headless Three.js smoke execution (verify factory returns a `THREE.Object3D` / `THREE.Group`, non-zero bounding box, finite coordinates, triangle budget check).
     - Automated thumbnail render (4 angles) attached to PR description.
4. **PR Creation & Maintainer Approval**:
   - If validation passes, the GitHub App creates branch `contrib/<github_user>/<component_id>-v<version>` in `img2threejs-components`, updates `registry.json` via CI/script, and opens a Pull Request with author attribution and render previews.
   - Maintainers review visual quality and merge. Merging triggers a webhook updating `component_submissions.status = 'approved'` in Supabase.

---

## 7. Vercel Publishing & Public Read-Only Viewer Strategy

### Comparison of Approaches
| Approach | Pros | Cons | Verdict |
|---|---|---|---|
| **Option A: Raw Source Fetch + Client Runtime Compile** | Zero build step | Exposes private/unminified source; slow client TypeScript compilation; breaks if dependencies drift | Reject |
| **Option B: Server-Side Headless Screenshot Gallery Only** | Very fast | Not interactive 3D; loses the core value proposition of exploring rooms | Reject for primary viewer (use for thumbnails only) |
| **Option C: Pre-Built Static Scene Bundle / GLB + Read-Only Three.js Viewer** | Fast load, zero arbitrary code execution in browser, hides raw editable TypeScript architecture from public visitors, scales cleanly on Vercel + CDN | Requires an isolated build worker step on publish | **Recommended** |

### Recommended Architecture
- When a developer clicks **Publish** in `img2threejs-platform`:
  1. Build worker clones the specific commit from the developer's repo into an ephemeral sandbox.
  2. Runs the project's scene/object factory in headless Node/Playwright or bundles a deterministic read-only **GLTF/GLB + scene metadata JSON** (camera presets, room bounds, read-only orbit/walkthrough config, lighting metadata) plus 4K/HD preview thumbnails.
  3. Uploads the compiled static asset bundle to object storage (Supabase Storage or Cloudflare R2) under `published/<project_id>/<version>/`.
  4. Vercel serves the Next.js viewer (`/explore/[slug]`), which loads *only* the static compiled asset and read-only camera/walkthrough controls—never exposing raw TypeScript factories or GitHub source unless the creator explicitly opts into open-source visibility.

---

## 8. Database Schema (Supabase / PostgreSQL)

Core relational tables (all protected with Row-Level Security):

- `profiles`: `id (uuid PK -> auth.users)`, `github_id (bigint unique)`, `github_username (text unique)`, `display_name`, `avatar_url`, `created_at`.
- `github_installations`: `id (uuid PK)`, `profile_id (FK)`, `installation_id (bigint unique)`, `account_login`, `created_at`.
- `projects`: `id (uuid PK)`, `owner_id (FK profiles)`, `slug (text)`, `title`, `mode ('mode-a' | 'mode-b')`, `visibility ('private' | 'unlisted' | 'public')`, `repo_full_name`, `default_branch`, `active_version_id (uuid nullable)`, `created_at`, `updated_at`. *(Unique `(owner_id, slug)`)*
- `project_versions`: `id (uuid PK)`, `project_id (FK)`, `commit_sha`, `build_status ('queued' | 'building' | 'ready' | 'failed')`, `bundle_url`, `thumbnail_url`, `build_log_url`, `created_at`.
- `component_submissions`: `id (uuid PK)`, `author_id (FK profiles)`, `component_id (text)`, `version (text)`, `source_repo`, `source_commit_sha`, `status ('pending' | 'validating' | 'pr_opened' | 'approved' | 'rejected')`, `pr_number (int)`, `pr_url`, `validation_report (jsonb)`, `created_at`, `updated_at`.
- `published_components`: `id (text PK)`, `author_id (FK profiles nullable)`, `category`, `name`, `description`, `version`, `registry_payload (jsonb)`, `thumbnail_url`, `approved_at`.
- `audit_logs`: `id (bigint PK)`, `actor_id (uuid nullable)`, `action`, `target_type`, `target_id`, `metadata (jsonb)`, `created_at`.

---

## 9. Security, Ownership & Authorization Model

- **Authentication**: Supabase Auth with GitHub OAuth. JWT verified on every mutating API route.
- **Database Authorization (RLS)**:
  - `projects`: `SELECT` allowed if `visibility = 'public'` OR `auth.uid() = owner_id`. `INSERT`/`UPDATE`/`DELETE` allowed **only** when `auth.uid() = owner_id`.
  - `project_versions`, `github_installations`: strictly `auth.uid() = owner_id`.
  - `component_submissions`: `SELECT` public for `approved`, otherwise `auth.uid() = author_id`.
- **Untrusted Code Isolation**:
  - Developer TypeScript code NEVER executes inside the Next.js/Vercel web server process.
  - All builds and component validations run in ephemeral containers with no network egress, non-root user, read-only rootfs, 2 vCPU / 2 GB RAM cap, and 120s timeout.
- **Webhook Security**: Reject any webhook missing valid `X-Hub-Signature-256` verified with `crypto.timingSafeEqual`.

---

## 10. Infrastructure & Free-Tier Feasibility (50 Initial Developers)

- **Estimated Load (50 active devs)**:
  - ~50–150 projects, ~10–30 publishes/day, ~5–15 component submissions/week, ~1,000–5,000 public viewer visits/month.
  - Storage: ~5–15 MB per published GLB+thumbnails -> ~1–3 GB total.
- **Free / Low-Cost Tier Feasibility**:
  - **Vercel Hobby/Pro**: Next.js frontend + lightweight API/webhook routes fit within free tier for MVP; upgrade to Pro (\$20/mo) when commercial/team seats are needed.
  - **Supabase Free Tier**: 500 MB PostgreSQL (plenty for metadata) + 1 GB Storage (tight if scenes are large; **Cloudflare R2** offers 10 GB/month free with zero egress fees and is recommended for GLB/texture bundles).
  - **Build Worker**: GitHub Actions (2,000 free minutes/month for private repos, unlimited for public repos) can serve as the isolated build/validation runner in Milestones 3–5 before moving to dedicated Fly.io/Cloud Run containers at scale.

---

## 11. Phased Implementation Roadmap

1. **Milestone 1 — Engine Preparation** *(Completed)*: Added `manifest.schema.json`, `scripts/components/discover_components.py`, tests, and architecture documentation in `A3JS` without breaking Mode A/Mode B or `my-house`.
2. **Milestone 2 — Component Library Repository Split** *(A3JS Published; A3JS-components Prepared Locally)*: Extracted `components/` into `D:\img2threejs-components` (`@a3js/components` v1.0.0 with `package-lock.json` and passing `tsc --noEmit` + 30/30 smoke tests) and pushed `A3JS` to `https://github.com/aswaa006/A3JS.git`. `A3JS-components` remote creation and GitHub branch protection require GitHub UI/CLI confirmation.
3. **Milestone 3 — Platform Foundation (`A3JS-platform`)** *(Implemented Locally)*: Created `D:\A3JS-platform` (Next.js App Router, Tailwind CSS, Supabase Auth, PostgreSQL schema + RLS migration `001_initial_schema.sql`, public site, and A3JS Dashboard). Live Supabase credentials are required to execute live 2-user Auth/RLS tests and deploy to Vercel.
4. **Milestone 4 — GitHub App & Automated Component Submissions**: Register GitHub App, implement webhook verification, `component.manifest.json` detection, sandboxed validation runner, and automated PRs to `img2threejs-components`.
5. **Milestone 5 — Public Read-Only 3D Publishing**: Implement static GLB/bundle build pipeline (GitHub Actions / Worker -> R2) and read-only Three.js viewer (`/explore/[id]`) with camera presets & walkthrough mode.
6. **Milestone 6 — Hardening & Observability**: Static AST security checks for component PRs, rate limiting, audit logs, and automated E2E tests.
7. **Milestone 7 — Community Launch (50+ Developers)**: Onboarding guide, maintainer review SLA, contributor attribution badges, and public launch.

---

## 12. Exact Files to Create / Modify (Milestone 1 vs. Future)

- **Milestone 1 (This Repo — Implemented Now)**:
  - `docs/architecture/ECOSYSTEM_ARCHITECTURE_AND_ROADMAP.md` *(new)*
  - `components/manifest.schema.json` *(new)*
  - `scripts/components/discover_components.py` *(new)*
  - `tests/components/test_component_registry.py` *(updated with discovery & schema tests)*
  - `docs/architecture/COMPONENT_LIBRARY_ARCHITECTURE.md` *(updated with discovery & manifest references)*
- **Future Milestones (Separate Repos)**:
  - `img2threejs-components`: `.github/workflows/validate-components.yml`, `CONTRIBUTING.md`, `scripts/sync-from-pr.py`.
  - `img2threejs-platform`: `app/explore/[slug]/page.tsx`, `app/dashboard/page.tsx`, `app/api/webhooks/github/route.ts`, `supabase/migrations/001_initial_schema.sql`, `worker/build-bundle.mjs`.

---

## 13. Migration & Compatibility Risks

1. **Relative Import Breakage on `components/` Split**: Components currently import `../../_shared/materials` inside `img2threejs-skill`. Mitigation: keep `_shared/materials.ts` inside `img2threejs-components` at the exact same relative depth and enforce via `validate_registry.py`.
2. **Existing `workspaces/aswath/projects/my-house/` Compatibility**: `my-house` references local paths and `runtime/server/preview-server.mjs`. Mitigation: do not alter `runtime/` import paths or `my-house` files during Milestone 1; future `img2threejs-components` sync must preserve `components/` path at repo root.
3. **Windows vs. Linux CI Path Mismatches**: Local developers run Windows 11 (`python3`), while CI/workers run Linux. Mitigation: use `pathlib.Path` / POSIX forward slashes in all manifests and registries (`validate_registry.py` already normalizes paths).
4. **Untrusted Three.js Code Execution**: Running user-submitted TypeScript in a shared Node/browser context risks XSS or SSRF. Mitigation: static AST allowlist + ephemeral `--network=none` build containers + static GLB output for public viewing.
