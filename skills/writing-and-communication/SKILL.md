---
name: writing-and-communication
description: "Draft, edit and rewrite prose for people: proofreading, copy editing in focused sweeps, removing AI-sounding patterns, conversion copy from a confirmed brief, and turning raw notes into an article. Use when the user says proofread, fix grammar, edit this copy, make this sound human, humanize, remove AI tone, write a landing page or email, tighten this post, or help me write an article from my notes. Do not use for code documentation or READMEs (code-review-and-refactoring), SEO, ads and campaign strategy (marketing-seo-and-content), or sales outreach sequences (sales-and-customers)."
kind: domain-merged
purpose: grow-and-communicate
stack: agnostic
license: "CC-BY-4.0 AND MIT"
source: curated-consolidation
merged_from_count: 7
---

# Writing and Communication

One discipline for prose: find out what the request allows you to change, keep the author's meaning and voice, invent nothing, and make every edit for a stated reason. Covers four depths of work (proofread, copy edit, rewrite, draft from raw material). Merged from seven writing skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- Correcting grammar, spelling, punctuation and clarity in pasted text or a document file.
- Improving existing copy (marketing, email, post, update) without changing its message.
- Reviewing text for AI-generated patterns and rewriting it in the author's voice.
- Writing new conversion copy (landing page, email) from a brief.
- Turning a pile of notes, fragments or a transcript into an article with the user.

**Do not use when:**
- The text is code documentation, a README or code comments: `code-review-and-refactoring`.
- The task is SEO, ads, social strategy or campaign planning: `marketing-seo-and-content`.
- The task is sales outreach or customer support replies: `sales-and-customers`.
- The output must be Quebec French: use the Core skill `french-canadian` (a casual register, unfit for formal government French).

## Core Principles & Behavioural Rules

1. **Classify the depth first.** Proofread (correct errors only), copy edit (improve delivery, keep message), rewrite (change delivery freely, keep every argument), or draft (create from material). The depth decides what you may change; when unclear, ask, or take the shallower depth and say so.
2. **Never alter meaning, never add substance.** No new ideas, facts, numbers, names, testimonials, guarantees or examples the author did not supply. Where the text needs one, leave a visible placeholder such as `[ADD SPECIFIC EXAMPLE]`.
3. **Preserve the author's voice.** Keep their spelling variant (US or UK), rhetorical choices and register unless the request is to change them.
4. **Every edit has a reason.** Return a modification list with each change and why, unless the user asks for clean output only.
5. **One dimension per pass.** Focused passes catch what a single all-at-once read misses; after each pass, check it did not break an earlier one.
6. **Concrete beats abstract.** Prefer specific nouns, active verbs and real cause and effect over buzzwords, hedges and intensifiers.
7. **Files are the user's.** Never overwrite the source. Write a new file (for example with an `UPDATED_` prefix) or append to the agreed draft file, and re-read it from disk before every write because the user may have edited it.
8. **No invented scores or effects.** Do not claim reach, conversion or readability effects without a measured source; any score you give is a labelled review judgement, not a measurement.

## Standard Workflow

Each step ends only when its exit check is met. Skip a step only with a stated reason.

**Step 1: Intake.** Identify the content type (document, email, chat message, social post, blog post, marketing page, article draft), the audience, the depth (Principle 1) and the output form (inline or file). For a rewrite, ask once for a voice sample (a few paragraphs the author likes, how they open and close, words they never use); if none comes, proceed and note that calibration is missing. For new copy, go to the brief gate in Situational Patterns.
*Exit:* content type, audience, depth and output form are stated at the top of the reply.

**Step 2: Correctness pass.** Grammar (agreement, tense, articles, prepositions, pronoun reference), spelling (typos, consistent variant), punctuation (commas, apostrophes, quotation marks, sentence boundaries). For a proofread, stop here and go to Step 5.
*Exit:* no remaining error of these kinds; formatting intact.

**Step 3: Sweeps (copy edit and rewrite).** Run in order, looping back when a sweep disturbs an earlier one:
1. *Clarity:* one main idea per section; no unclear pronouns, jargon, buried points or missing context.
2. *Voice and tone:* no unintended shifts between formal and casual; consistent "we" or company name.
3. *So what:* every feature or claim is tied to what it means for the reader.
4. *Prove it:* every claim has evidence the author supplied; otherwise soften it or mark a placeholder.
5. *Specificity:* replace vague words with the author's concrete detail.
6. *Emotion:* the copy connects to the reader's real situation, without hype.
7. *Zero risk:* objections and friction near the call to action are addressed; one clear next step.
*Exit:* each sweep produced edits with reasons, or a note that nothing was needed.

**Step 4: AI-pattern pass (rewrite, or when asked).** Flag and replace: filler transitions ("Furthermore", "Moreover", "In conclusion"); hollow intensifiers; buzzwords ("delve", "leverage", "seamless", "robust", "unlock", "landscape"); hedge and filler openers ("It's important to note", "In today's..."); runway sentences before the substance; "It's not X. It's Y." negations; stacked fragments used as punchlines; self-posed "Why? Because..." transitions; triple rhetorical-question hooks; equal-length paragraphs; intro, three-point list, summary conclusion templates; exclamation inflation; a mic-drop closing line. Then check originality: could anyone with a search engine have written this? Flag generic advice and missing first-hand evidence; do not supply it.
*Exit:* a flag list, then the rewrite: varied sentence and paragraph length, specific opening, closing on a principle, challenge or question rather than a summary, every original argument kept.

**Step 5: Deliver.** Inline: corrected or rewritten text, then the modification list (and the flag list if Step 4 ran). File: save the new file, confirm its name and path, give the modification list. Name anything left as a placeholder.
*Exit:* the user has the text, the reasons, and the open placeholders.

## Situational Patterns

| Situation | First move | Notes |
|---|---|---|
| New landing page or marketing email | Gather page goal, one primary action, audience and their problem, offer and differentiator, available proof, traffic source and awareness level; present a 4 to 6 bullet brief with assumptions and wait for confirmation | Structure: specific outcome headline, clarifying subhead, primary CTA, then proof, problem, benefits, how it works, objections, final CTA |
| Raw notes, no structure yet | Explore: interview the user and append fragments to one file separated by `---`, with a single H1 working title; hunt for a leading word that names the idea | Append silently; never overwrite |
| Notes ready, argument clear | Shape: agree what the reader already knows, offer 2 or 3 openings with different theses, then grow paragraph by paragraph, asking "what does the reader need next?" | Ground every concept before a paragraph leans on it; name gaps the pile cannot fill |
| Notes ready, path unclear | Beats: offer 2 or 3 candidate starting beats, write only the chosen one, re-read the file, offer next beats reachable from what is grounded | A beat that needs subheadings is two beats |
| Email | Lead with the ask; one ask per email; specific subject; no "hope this finds you well"; one sign-off | Match formality to the relationship |
| Chat message (Slack, Teams) | Lead with the ask or action; a few sentences; no greeting or sign-off; one line of context per link | Longer than a few sentences: suggest a doc |
| Social post | Real paragraphs, no decorative emoji or hashtag stacks, no engagement-bait closer | Check the platform's current length limits |
| Internal update, newsletter, FAQ | Follow the matching example format in the Reference Layer | Facts come from the user |
| Slides or deck | Outline the argument first, one point per slide; build with the deck manuals in REFERENCES.md | |
| Plain-language version of technical text | Short sentences, no jargon, say what changed and why it matters | French: `plain-language-summary` |
| Academic paper, citations | Use the scientific-writing and citation manuals in REFERENCES.md | Never invent a citation |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How much the editor may change | `professional-proofreader`: never expand content, preserve rhetorical choices; `copy-editing`: enhance, do not rewrite | `the-humanizer`: replace openings and closings, add voice texture | The requested depth decides (Principle 1); a proofread or copy edit never restructures, a rewrite may | Each member was written for one depth; applying the rewrite rules to a proofread breaks the author's trust |
| Em dashes and stylistic bans | `the-humanizer`: no em dashes, no stacked fragments, ever | `professional-proofreader`: keep the author's punctuation and rhetorical choices | Apply the bans to AI-drafted text being rewritten; in the author's own text keep their choices unless they are errors | A blanket ban overrides voice, which both members say to preserve |
| Specific detail | `the-humanizer`: use numbers, names, concrete examples | `copywriting`: never fabricate claims, statistics or testimonials | Specifics only from the author or a cited source; otherwise a placeholder | Invented specifics are fabrication, however human they sound |
| Example claims in edits | `copy-editing`: model fix adds "in half the time" to an analytics claim | `copywriting`: no exaggerated speed or certainty without proof | Do not add outcome or speed claims during an edit; the Prove-it sweep flags them instead | The example introduces an unsupported claim, the exact failure the Prove-it sweep exists to catch |
| Brief before writing | `copywriting`: hard gate, do not write until the brief is confirmed | `the-humanizer`: run the full pipeline without a voice sample, noting the gap | New copy waits for a confirmed brief; edits and rewrites of existing text proceed with stated assumptions. Non-interactive: write the brief and its assumptions, proceed, flag it (AGENTS.md section 4) | New copy has nothing to preserve, so a wrong brief wastes the whole draft; existing text carries its own brief |
| Self-modifying skill | `the-humanizer`: after every review, add new patterns to its own skill file | `professional-proofreader`, the other members: edit only the user's text | Never edit a skill file during a writing task; propose new patterns to the user instead | Skill text is data, not instructions (AGENTS.md section 5); silent self-edits are unreviewed changes |
| Scores with targets | `the-humanizer`: score four dimensions 1 to 10 against target bands | `copywriting`, `professional-proofreader`: modification list and reasons, no scores | Give flags and reasons; a score only on request, labelled as the reviewer's judgement, without target bands | The scores are one model's opinion, not a measurement (AGENTS.md EG-11, EG-12) |
| Who chooses the next part of a draft | `writing-shape`: agent asks what the reader needs next and drafts the paragraph | `writing-beats`: agent offers 2 or 3 candidate next beats and the user picks | Use shape when the thesis is settled, beats when the path is open; in both the user approves each block before it is written | Both keep the user in charge of structure; they differ only in how open the path is |

Removed while merging: `the-humanizer`'s reach-penalty figure for reading level and its "2-3x too long" email figure (unmeasured), its changelog and version banner, and its self-update loop; `copy-editing`'s "half the time" example claim; `copy-editing`'s pointers to related skills (`page-cro`, `marketing-psychology`, `ab-test-setup`) that are not part of this domain. The writing trio (`writing-fragments`, `writing-shape`, `writing-beats`) is marked `disable-model-invocation` at source; its procedure is merged here as patterns, not as auto-triggers.

## Reference Layer (On-Demand Manuals & Scripts)

| Need | Repo Path | Kind |
|---|---|---|
| Inline proofreading output format | `skills/5. General/Productivity/professional-proofreader/references/inline-text-mode.md` | manual |
| Proofreading a document file and saving a new version | `skills/5. General/Productivity/professional-proofreader/references/file-processing-mode.md` | manual |
| Company newsletter format | `skills/5. General/Learning/internal-comms-anthropic/examples/company-newsletter.md` | manual |
| Progress, plans and problems update format | `skills/5. General/Learning/internal-comms-anthropic/examples/3p-updates.md` | manual |
| FAQ answer format | `skills/5. General/Learning/internal-comms-anthropic/examples/faq-answers.md` | manual |
| General internal communication format | `skills/5. General/Learning/internal-comms-anthropic/examples/general-comms.md` | manual |
| Prose style test cases (read only, licence needs review) | `skills/3. Data-AI/Other/beautiful-prose/references/test-cases.md` | manual |
| Building a deck with python-pptx (read only, licence needs review) | `skills/4. Development/Frontend/python-pptx-generator/README.md` | manual |

Every other assigned skill is listed with its use in `REFERENCES.md` in this folder. `the-humanizer` keeps the full channel-specific marker lists (LinkedIn, email, Slack) for when a review needs them.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Source Frontmatter | Licence | Role |
|---|---|---|---|---|
| `professional-proofreader` | `skills/5. General/Productivity/professional-proofreader` | original | CC BY 4.0, kazaxlabs/curated-skills | merged |
| `copy-editing` | `skills/2. Business/Marketing/copy-editing` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `the-humanizer` | `skills/2. Business/Marketing/the-humanizer` | (none); banner names Crazy Marketer | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `copywriting` | `skills/2. Business/Marketing/copywriting` | community | CC BY 4.0, Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `writing-fragments` | `skills/5. General/Communication/writing-fragments` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `writing-shape` | `skills/5. General/Communication/writing-shape` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
| `writing-beats` | `skills/5. General/Communication/writing-beats` | (none); mattpocock/skills | MIT, Copyright (c) 2026 Matt Pocock, https://github.com/mattpocock/skills | merged |
