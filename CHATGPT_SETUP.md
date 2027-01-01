# Using ChatGPT as the Prompt Generator for `img2threejs`

This repository includes a **single-file master instruction document** that teaches ChatGPT the entire `img2threejs` architecture so it can turn your reference photographs into complete, image-grounded **Mode A** (individual object/character) or **Mode B** (multi-view complete scene/environment) execution prompts for **Google Antigravity**.

> **Important:** Storing `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` in this repository does **not** automatically install it into your ChatGPT account. You only need to upload this **one file** to ChatGPT once.

---

## 1. One-Time Setup (Upload One File)

Master file: [`IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md`](IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md)

Choose either method:

1. **ChatGPT Project (Recommended)**
   - Open ChatGPT and create a **Project** (e.g., `img2threejs Prompt Architect`).
   - Upload `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` to the Project files (or paste its contents into the Project's **Instructions**).
2. **Custom GPT**
   - Create a Custom GPT and upload `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` as a **Knowledge** file (or paste it into **Instructions**).

*(For single-chat use without a Project, paste `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` once at the start of a chat.)*

---

## 2. Every New Task (Just Upload Photographs)

1. Open your ChatGPT Project / Custom GPT.
2. **Upload your reference photograph(s)** (with or without a short note):
   - **Mode A (Object / Character)**: 1 or more photos of the object or person.
   - **Mode B (Complete Room / Environment)**: 1 or more photos of the **same physical room** from different viewpoints.
3. ChatGPT **automatically** detects Mode A or Mode B, analyses the visible details, and outputs **one complete, copy-pasteable Antigravity prompt** (no repetitive setup instructions needed).

---

## 3. Execute in Google Antigravity

1. Open this repository (`img2threejs`) in **Google Antigravity**.
2. Start a chat and **attach the exact same original reference photographs** (ChatGPT only generates text; Antigravity still needs the images for visual analysis and comparison).
3. **Paste the generated prompt** from ChatGPT into Antigravity and send it.
4. Antigravity executes `.agents/skills/img2threejs/SKILL.md`:
   - **Mode A**: `ObjectSculptSpec`, 8 sculpting passes (`blockout → optimization`), procedural `createModel.ts`, Playwright renders, and visual comparison.
   - **Mode B**: Camera registration (`camera-poses.json`), `SceneSculptSpec`, `ArchitectureSculptSpec` per architectural component, Mode A per unique object, `EnvironmentLightingSpec`, spatial validation, and modular scene assembly.

---

## 4. Inspect the Resulting Three.js Scene

- **Saved renders & comparison sheets**: Check `renders/` (Mode A) or `final-renders/` (Mode B) inside `workspaces/<owner>/projects/<project-name>/`.
- **Interactive Chrome preview**: If a local preview server is running (e.g. `node scene/preview-server.mjs`), open the reported `http://127.0.0.1:<port>/` URL in Chrome to orbit, inspect in first/third-person, toggle ceilings, and select/edit individual components.
