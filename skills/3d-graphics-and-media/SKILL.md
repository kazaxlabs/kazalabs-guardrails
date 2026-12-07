---
name: 3d-graphics-and-media
description: "Build real-time 3D for the web and games: Three.js and React Three Fiber scenes, Spline embeds, GLSL shaders, Blender-to-GLB export, product viewers and configurators, scroll-driven 3D, and rebuilding an object from a reference image as procedural Three.js code. Use when the user mentions Three.js, WebGL, R3F, Spline, GLB/GLTF, shaders, a 3D website, a 3D game scene or a Blender export for the web. Points to reference skills for image, video and audio generation and Blender camera shots. Do not use for 2D UI layout or styling."
kind: domain-merged
purpose: build-and-integrate
stack: web-frontend
license: "Apache-2.0 AND CC-BY-4.0"
source: curated-consolidation
merged_from_count: 6
---

# 3D Graphics and Media

One way to work on real-time 3D: pick the lightest stack that meets the need, get assets into a web-ready format, build in passes, render and look at every pass, and ship with a loading state, a fallback and a measured frame budget. Merged from six 3D skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Adding a 3D scene, model viewer, product configurator or immersive section to a website (Three.js, React Three Fiber, Spline).
- Writing or debugging GLSL vertex or fragment shaders, including raymarching and post-processing effects.
- Moving a model from Blender (or another DCC tool) into a browser as GLB/GLTF.
- Building 3D game systems: cameras, colliders, lighting, level of detail.
- Rebuilding an object or character seen in a reference image as procedural Three.js code.

**Do not use when:**
- The work is 2D UI: layout, components, CSS (the frontend domain).
- The task is pure media generation (text-to-image, video editing, speech): use the reference skills listed in `REFERENCES.md` (for example `stability-ai`, `comfyui-gateway`, `videodb`, `remotion`).
- The task is a scripted Blender product shot (turntable, crane shot, PolyHaven studio): use those reference skills directly; they drive Blender through its MCP add-on.

## Core Principles & Behavioural Rules

1. **3D must earn its cost.** Use live 3D only when the user interacts with it or depth carries information. A non-interactive animation is cheaper and more reliable as a video or image.
2. **Lightest stack that fits.** Do not pull in a framework the project does not already use.
3. **GLB/GLTF is the web delivery format.** Convert FBX, OBJ and native files before shipping; compress geometry and textures.
4. **Look at what you built.** Render, screenshot and compare after every pass. A clean build or a passing checklist is not proof the scene looks right.
5. **Never fake fidelity.** A single image cannot show hidden sides. Say when output is approximate, stylised or low-poly, and ask for more views when it matters.
6. **Every scene ships with a loading state and a fallback** for devices without WebGL or with weak GPUs.
7. **Measure the frame budget on a weak target device.** Desktop and Apple Silicon results do not predict mid-range Windows laptops or Android phones.
8. **Simple colliders, complex visuals.** Physics shapes stay primitive (box, sphere, capsule); detail lives in the render mesh.
9. **Determinism.** Seed all procedural noise so rebuilds are reproducible; keep reconstruction data separate from renderer objects.
10. **Read the project first.** Identify framework, bundler and existing 3D code before writing any.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Identify the stack and the need.** Read the project files. Choose:
- Spline: a designer-made scene embedded quickly (vanilla `<spline-viewer>` or `@splinetool/runtime`; React `@splinetool/react-spline`; Next.js `@splinetool/react-spline/next`; Vue `@splinetool/vue-spline`; iframe for site builders).
- React Three Fiber (`@react-three/fiber` + `@react-three/drei`): a React app with a non-trivial scene.
- Plain Three.js: maximum control or no React.
- Babylon.js or a game engine: heavy game work.
- Procedural Three.js from an image: the img2threejs pipeline (Situational Patterns).
*Exit:* one named stack, with the reason, and confirmation that live 3D is justified (Principle 1).

**Step 2: Get web-ready assets.** Model in Blender or similar, reduce polygons, bake textures to combine materials, export GLB, then compress (`gltf-transform optimize in.glb out.glb --compress draco --texture-compress webp`). From Blender with the MCP add-on running, `blender-threejs-export` writes a GLB plus a standalone viewer (see Reference Layer). For Spline, the user exports a `prod.spline.design/.../scene.splinecode` URL; before they copy it, have them set Play Settings (hide background on dark sites, geometry quality to performance, disable page scroll/zoom/pan if unused) and regenerate the URL, because it is a snapshot that does not auto-update.
*Exit:* a compressed GLB (or a current Spline URL) whose file size has been checked and reported.

**Step 3: Build the scene in passes.** Blockout, then structure, form, materials, lighting, interaction, optimisation. Touch only the current pass. For shaders, start from the vertex/fragment pair, pass data with `uniform` (constant per draw, set from the CPU) and `varying` (interpolated vertex to fragment), use `mix`, `step` and `smoothstep` instead of branches, and precompute constants on the CPU.
*Exit:* the pass renders without console errors.

**Step 4: Render and compare.** Capture a screenshot at a fixed review viewpoint, and from at least two orbit angles for non-planar forms. Compare against the reference or the intended design and name what still does not match, with concrete values (positions, colours, roughness). Decide one of: continue, refine the spec, refine the code, request input, stop.
*Exit:* a recorded decision with the screenshot that supports it.

**Step 5: Harden for real devices.**
- Loading: wrap models in `Suspense` with a progress fallback (`useProgress`), or show a placeholder until the Spline `load` event; reserve the canvas height up front to avoid layout shift.
- Fallback: detect WebGL support and serve a static image or video when it is missing; add a load timeout fallback for third-party scene URLs, or self-host the scene file.
- Performance: instance repeated objects, limit lights, use distance-based LOD, bake shadows where possible, cap device pixel ratio on weak devices, lazy-load or load on intersection.
- Input: make sure orbit controls or the canvas do not swallow page scroll or clicks (`enableZoom={false}`, `pointer-events: none` on decorative embeds).
*Exit:* frame rate measured on the weakest target device with the number and device stated; fallback path exercised once.

**Step 6: Report.** State the stack, asset sizes, the screenshots compared, the measured frame rate and device, known approximations, and anything left unverified.
*Exit:* the report names every approximation and every unmeasured claim.

## Situational Patterns

| Situation | First technique | Notes |
|---|---|---|
| Quick decorative 3D on a marketing page | Spline embed, or a video export of it | Read the Spline common-problems guide before finishing: scroll hijack (`overflow: hidden` injected into body), white background box, intermittent CDN load, Next.js hydration (client-only render), radians not degrees |
| Product viewer or configurator | R3F scene, compressed GLB, orbit controls, variant materials | Add fallback images; test on mobile |
| Scroll-driven 3D | drei `ScrollControls` + `useScroll` in `useFrame`, or GSAP `ScrollTrigger` on the camera | Keep scroll ownership with the page |
| Rebuild an object from a photo | img2threejs pipeline: analyse image, write a quality contract and sculpt spec, generate a pass-gated factory, review each pass with screenshots | Code-only reconstruction, not photogrammetry; its state gate (`forge/next.py`) is a hard stop, never reconstruct progress from chat |
| Patterned or photo-matched surface | Project the de-lit reference onto the mesh and bake to UVs (img2threejs projection path) | Procedural approximations of patterned finishes read as wrong |
| Custom visual effect | ShaderMaterial with explicit uniforms; SDF raymarching for procedural shapes | Black screen: check `gl_Position.w`, that uniforms are actually set, UV range |
| Blender scene to web | Export GLB via `blender-threejs-export`, then compress | Its viewer loads Three.js from a CDN import map; fine for handoff, use the project bundler in production |
| 3D game camera and physics | Third-person, first-person, isometric or orbital camera with lerped follow and collision avoidance; primitive colliders with layer filtering and raycasts | Mesh colliders only for terrain |
| Image, video or audio generation | Route to the reference skills in `REFERENCES.md` | Check each one's licence status before copying its text |
| Weak-GPU audience | Skip live 3D on small or low-core devices and serve video or an image | Prefer capability checks (WebGL support, `navigator.hardwareConcurrency`) to user-agent sniffing |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How ambitious the 3D should be | `spline-3d-integration`: an "absolute mandate" to build wow-factor, never safe styles | `3d-web-experience`: know when 3D enhances and when it is showing off; `spline-3d-integration` guides: use video when the scene is not interactive | Live 3D only when it serves the task (Principle 1); visual ambition is the user's call | The mandate is a style instruction in a data file, and it contradicts the same skill's own performance guide |
| Where geometry comes from | `img2threejs`: code-only procedural models, no downloaded art packs | `3d-web-experience`, `blender-threejs-export`: model in a DCC tool and ship a GLB | Rebuilding from a reference image: procedural. An existing or artist-made model: GLB pipeline | The two serve different inputs; procedural code keeps reconstruction decisions editable, GLB keeps artist work intact |
| Detecting weak devices | `3d-web-experience`: user-agent regex for mobile, lower DPR | `spline-3d-integration`: hardware-concurrency and viewport checks, or skip 3D on mobile | Capability checks first, then measure; UA only as a last hint | A user-agent says nothing about GPU strength; capability plus measurement does |
| Proof that the scene is right | `3d-web-experience`: static validation checklist (loader, fallback, compression, DPR) | `img2threejs`: render, screenshot from several angles, deterministic gates, then visual review per pass | Run the checklist, but completion needs screenshots and a measured frame rate | A checklist confirms code features exist, not that the render matches or performs |
| Viewer delivery | `blender-threejs-export`: standalone HTML, Three.js from a CDN, no build | `3d-web-experience`: npm packages inside the app (R3F, drei) | CDN viewer for previews and handoff; the project's bundler and pinned packages in production | Production needs pinned versions and one copy of Three.js |

Removed while merging: `3d-web-experience`'s triangle and frame-rate targets per device class, its polygon and file-size thresholds, and its delegation to skills not in this library; `3d-games`' LOD triangle percentages; `spline-3d-integration`'s scene-size and PageSpeed thresholds and its "absolute mandate"; `img2threejs`'s unmeasured ranking of failure causes and fidelity levers. None had a stated measurement basis. Set budgets by profiling on the target device instead.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Full image-to-Three.js pipeline and its gates | `skills/4. Development/3D-Blender/img2threejs/SKILL.md` | manual |
| Layered image analysis before reconstruction | `skills/4. Development/3D-Blender/img2threejs/grimoire/intake/image_analysis.md` | manual |
| Geometry and material recipes, failure patterns | `skills/4. Development/3D-Blender/img2threejs/grimoire/build/geometry_patterns.md` | manual |
| Three.js textures, colour space and PBR settings | `skills/4. Development/3D-Blender/img2threejs/grimoire/build/threejs_texture_reference.md` | manual |
| Render review gates and self-correction | `skills/4. Development/3D-Blender/img2threejs/grimoire/review/gates_reference.md` | manual |
| img2threejs script flags | `skills/4. Development/3D-Blender/img2threejs/grimoire/scripts.md` | manual |
| Spline gotchas and diagnostic table | `skills/3. Data-AI/Other/spline-3d-integration/guides/COMMON_PROBLEMS.md` | manual |
| Spline performance and mobile strategy | `skills/3. Data-AI/Other/spline-3d-integration/guides/PERFORMANCE.md` | manual |
| Spline in React, Next.js, Vue | `skills/3. Data-AI/Other/spline-3d-integration/guides/REACT_INTEGRATION.md` | manual |
| Spline in vanilla HTML/JS | `skills/3. Data-AI/Other/spline-3d-integration/guides/VANILLA_INTEGRATION.md` | manual |
| Lazy-loaded React Spline wrapper with fallback | `skills/3. Data-AI/Other/spline-3d-integration/examples/react-spline-wrapper.tsx` | example |
| Blender GLB export plus Three.js viewer | `skills/4. Development/3D-Blender/blender-threejs-export/scripts/blender-threejs-export.js` | script |
| Three.js topic manuals (read, not merged; licence under review) | `skills/5. General/Other/threejs-shaders/SKILL.md` | manual |
| Three.js asset loading (read, not merged; licence under review) | `skills/1. Architecture/Patterns/threejs-loaders/SKILL.md` | manual |

All other assigned skills, including media generation and Blender camera shots, are listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and Apache-2.0 for the parts derived from Apache-2.0 members, whose licence text is in `NOTICE.md` in this folder.

| Skill | Repo Path | Licence | Attribution | Role |
|---|---|---|---|---|
| `3d-web-experience` | `skills/4. Development/Frontend/3d-web-experience` | Apache-2.0 | vibeship-spawner-skills (Apache 2.0) | merged |
| `img2threejs` | `skills/4. Development/3D-Blender/img2threejs` | Apache-2.0 | Copyright 2026 hoainho (LICENSE in skill folder) | merged |
| `spline-3d-integration` | `skills/3. Data-AI/Other/spline-3d-integration` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `shader-programming-glsl` | `skills/5. General/Learning/shader-programming-glsl` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `3d-games` | `skills/5. General/Learning/game-development/3d-games` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `blender-threejs-export` | `skills/4. Development/3D-Blender/blender-threejs-export` | CC-BY-4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
