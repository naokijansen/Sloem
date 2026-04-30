{\rtf1\ansi\ansicpg1252\cocoartf2867
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 # Raven Mascot Roadmap\
\
## Goal\
Create a minimalist raven mascot that is **symbolic and meditative** \'97 a **silent witness**, not a companion or coach.  \
Polish comparable to Duolingo-level corporate illustration, but **subdued, restrained, serious**.\
\
## Non-negotiables (Design Principles)\
- **Legible at app icon size**\
- **No anthropomorphic gestures** or cartoon exaggeration\
- **Flat vector look**: no outlines, no texture, no feather detail\
- **No gradients / highlights / lighting effects**\
- **Deep charcoal black** with warm undertones + **slightly lighter belly**\
- **Eyes**: simple, half-lidded; contemplative; not cute, not expressive\
- **No smile**, no props, no accessories, no background elements\
\
---\
\
## Definition of \'93Locked\'94\
The mascot is considered **locked** when you have:\
1. **Canonical master** asset (vector) with fixed proportions\
2. A **tight variant system leading to consistent outputs** (pose/expression rules)\
3. A **repeatable ComfyUI workflow** that reproduces variants without drifting style\
4. A **proof grid** demonstrating legibility and consistency at small sizes\
5. Versioned files + exports that can be used across the product\
\
---\
\
## Phase 1 \'97 Character Bible (Guardrails)\
**Deliverables**\
- `raven_bible.md` (1 page)\
- Reference sheet (single image: canonical + callouts)\
\
**Contents**\
- Identity: \'93silent witness\'94 tone definition\
- Shape rules: egg body + oversized round head, tucked wings, short legs, small beak\
- Face rules: half-lidded eyes only, no mouth expression range\
- Rendering rules: flat vector, minimal soft shading only (no gradients/highlights)\
- Palette: exact swatches for charcoal + belly contrast\
- Hard bans: gestures, props, accessories, feather texture, outlines\
\
**Exit criteria**\
- Anyone else could judge whether an image matches the mascot style.\
\
---\
\
## Phase 2 \'97 Exploration (Diverge Fast)\
**Deliverables**\
- 20\'9640 AI candidates (contact sheet)\
- Short notes: what varies / what stays fixed\
\
**Method**\
- Keep prompt constant (your V1 prompt).\
- Only vary:\
  - head/body ratio (subtle)\
  - eye shape and eyelid openness (within calm range)\
  - beak size (small, understated)\
  - belly contrast (gentle)\
  - leg visibility (short, minimal)\
\
**Quality gate**\
- If it fails at **32px**, it\'92s not a mascot candidate.\
\
---\
\
## Phase 3 \'97 Selection (Converge)\
**Deliverables**\
- Choose top 3 finalists\
- Choose 1 canonical direction: **Raven v1.0 candidate**\
\
**Selection checklist**\
- Reads as raven at 32px (silhouette + beak + eye)\
- Neutral/calm (not cute, not angry, not goofy)\
- Simple geometry suitable for vector rebuilding\
- No accidental detail (feather texture, outlines, gradients)\
\
---\
\
## Phase 4 \'97 Vector Lock (Make it Yours)\
**Deliverables**\
- `raven_master.svg` (canonical geometry)\
- (Optional) Figma component with constraints\
- Exports: PNGs (32, 64, 128, 256, 512, 1024), plus PDF\
\
**Tasks**\
- Rebuild canonical raven as clean vector:\
  - consistent radii\
  - consistent spacing and alignment\
  - controlled shading shapes (if used at all)\
- Define canonical proportions (measurable):\
  - head-to-body ratio\
  - eye size/position\
  - beak size/position\
  - wing placement\
  - belly area shape/coverage\
\
**Exit criteria**\
- The raven looks identical across exports, crisp at icon sizes.\
\
---\
\
## Phase 5 \'97 Variant System (Allowed Change Only)\
**Deliverables**\
- `variant_rules.md`\
- Variant parameter list (small, strict)\
\
**Allowed variants (tight)**\
- Pose: front-facing + limited approved angles (e.g., slight 3/4)\
- Head tilt: limited degrees, subtle only\
- Eyes: 3\'965 approved eyelid openness levels (still half-lidded)\
- Wings: tucked only; micro changes in spacing acceptable\
- Shading: same style; intensity stays within a narrow range\
\
**Explicitly disallowed**\
- Smiles, eyebrows, strong emotions\
- Props, accessories, background elements\
- Feather detail, texture, outlines, gradients/highlights\
- \'93Action poses\'94 or anthropomorphic gestures\
\
**Exit criteria**\
- You can describe any new image as: \'93Raven v1.0 with parameters X/Y/Z.\'94\
\
---\
\
## Phase 6 \'97 ComfyUI Consistency Pipeline (Production Generator)\
**Deliverables**\
- `comfyui_workflow_v1.json`\
- `comfyui_runbook.md` (how to run, what to change, what not to touch)\
\
**Pipeline intent**\
- Lock the character identity + style from `raven_master` reference\
- Allow controlled pose/expression within variant rules\
\
**Outputs**\
- Pose sheet: 8\'9612 approved poses\
- Expression sheet: 6\'969 approved eye/tilt combos\
- All pass the proof grid (next phase)\
\
**Exit criteria**\
- Running the workflow twice yields consistent results (no style drift).\
\
---\
\
## Phase 7 \'97 Proof Grid (Quality Gate)\
**Deliverables**\
- `proof_grid_v1.png` showing each variant at:\
  - 32px, 64px, 128px on white\
  - (Optional) dark background if needed by product UI\
\
**Pass criteria**\
- Recognizably the same raven across all variants\
- Icon-size legibility intact (silhouette + eye + beak)\
- No unwanted artifacts (texture, outlines, gradients/highlights)\
- Emotional tone remains \'93silent witness\'94\
\
---\
\
## Phase 8 \'97 Lock Release (Version + Package)\
**Deliverables**\
- Versioned folder:\
  - `/design/mascot/raven/v1.0/`\
    - `raven_master.svg`\
    - `palette.json` (or `.ase`)\
    - `variant_rules.md`\
    - `comfyui_workflow_v1.json`\
    - `comfyui_runbook.md`\
    - `/exports/` (PNG sizes, PDF)\
    - `proof_grid_v1.png`\
\
**Process rule**\
- Any change to core proportions or geometry \uc0\u8594  **v2.0**, not a tweak.\
\
---\
\
## Immediate Next Actions (What to do first)\
1. Generate **25 candidates** using the V1 prompt (no prompt edits yet).\
2. Downscale each to **32px** and shortlist the best **3**.\
3. Choose the canonical candidate (v1.0 direction).\
4. Vector rebuild into `raven_master.svg`.\
5. Write `variant_rules.md`, then build ComfyUI workflow around those rules (not before).\
\
---\
\
## Current V1 Prompt (Reference)\
> A minimalist raven mascot on a plain white background. Flat vector illustration style with smooth, rounded geometric shapes. Clean corporate illustration, no texture, no feather detail, no outlines or sketch lines. The raven has a compact, egg-shaped body and a slightly oversized round head. Short legs, small tucked wings close to the body. Calm, stationary posture facing forward. Eyes are simple and half-lidded\'97quiet, observant, contemplative. Not expressive, not cute, not playful. Small, understated beak. Color palette: deep charcoal black with subtle warm undertones, with a slightly lighter belly for gentle contrast. Minimal soft shading only to suggest volume\'97no gradients, no lighting effects, no highlights. No smile, no exaggerated emotions, no cartoon exaggeration, no anthropomorphic gestures, no motion, no props, no accessories, no background elements. The character feels symbolic and meditative\'97a silent witness rather than a companion or coach. Designed to remain clear and legible at small app icon sizes. Style inspired by modern tech illustration systems (Duolingo-level polish, Stripe, fintech apps), but subdued, restrained, and serious. Gentle rounded geometry, calm proportions, quiet presence.}