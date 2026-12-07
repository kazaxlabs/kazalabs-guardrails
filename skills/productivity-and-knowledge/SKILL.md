---
name: productivity-and-knowledge
description: "Turn raw material into notes someone can act on and find later: transcribe an audio or video recording, summarise a YouTube video, ingest a transcript into a markdown vault, write meeting minutes with decisions and actions, keep a decision log, draft an async standup from commits, tickets and notes, or restructure messy text into hierarchical bullets. Use when the user says transcribe, summarise this video, meeting notes, minutes, compte rendu, standup, log this decision, or bullet this. Do not use for long-form documents for other readers, research reports, teaching or tutorials, Obsidian file formats, or SR&ED filings: see REFERENCES.md."
kind: domain-merged
purpose: coordinate-and-harness
stack: agnostic
license: CC-BY-4.0 AND MIT
source: curated-consolidation
merged_from_count: 7
---

# Productivity and Knowledge

One loop for capturing knowledge: get a faithful source text, separate what was said from what was decided and what someone will do, write it in the shape the reader needs, and file it where it will be found again. Merged from seven capture and note-taking skills; see Credits & Licences.

## Scope & Boundaries

**Use when:**
- A recording (meeting, interview, lecture, podcast) must become a transcript, minutes or a summary.
- A YouTube URL must become a summary or a vault note.
- Notes or a transcript must become a meeting report with decisions and actions.
- Someone settles a question and it should be recorded, or a settled question is about to be reopened.
- A daily or async standup must be drafted from commits, tickets, calendar and notes.
- Dense or messy text must be restructured into clean hierarchical bullets.

**Do not use when:**
- The output is a long document for other readers (spec, proposal, RFC): `doc-coauthoring`.
- The task is research across sources (`last30days`, `deep-research`, `research`, `search-specialist`) or querying NotebookLM (`notebooklm`).
- The task is teaching (`teach`, `explain-like-socrates`, `tutorial-engineer`, `scaffold-exercises`).
- The task is an Obsidian file format (`obsidian-markdown`, `obsidian-bases`, `json-canvas`, `obsidian-cli`, `obsidian-clipper-template-creator`).
- The minutes are a formal board or shareholder record (procès-verbal): that is a legal document for the owner and advisers.
- The work is real-time voice agents (`daily`): that is a build task, not note-taking.

## Core Principles & Behavioural Rules

1. **Nothing that was not in the source.** Every decision, action, owner, date and number must trace to the input. When the input is ambiguous, write "to confirm" and list it under open questions.
2. **Discussed, decided, to do: keep them apart.** Only a clear agreement is a decision; a suggestion nobody accepted is a discussion point. Keyword hits ("will", "should", "agreed") are leads to check, not decisions.
3. **Every action has a verb, one owner and a due date**, or "to confirm". Never invent an owner or a date.
4. **Keep numbers exactly as said** and mark the ones that were estimates.
5. **Protect people.** No secrets, passwords, tokens or account codes anywhere. Refer to customers and other third parties by file or reference number, not name, phone, e-mail or address. Label diarised speakers "Speaker 1, 2..." until the user confirms who they are.
6. **Process locally by default.** Summarise in this session. Do not send a transcript or recording to another CLI, cloud API or service without the user's consent.
7. **Consent before installing.** If a tool is missing, show the install command and ask; do not install silently.
8. **Do not send.** Sharing minutes or a standup outside the workspace is the user's call; offer a short e-mail version instead.
9. **Decisions are append-only.** Never rewrite or delete an old decision entry; supersede it with a new one.

## Standard Workflow

Each step ends only when its exit check is met.

**Step 1: Classify the request.** Name the source (audio or video file, YouTube URL, transcript, rough notes, commits and tickets, pasted text) and the output (transcript, summary, vault note, minutes, decision entry, standup, bullets). Ask once, in one short list, for anything essential that is missing (date, attendees, language, where to save); otherwise proceed and mark gaps "to confirm".
*Exit:* one source and one output named.

**Step 2: Get a faithful source text.**
- *Audio or video file:* check for `faster-whisper` or `whisper`, and `ffmpeg` for format conversion. Validate the file exists and its format (MP3, WAV, M4A, OGG, FLAC, WEBM, MP4); convert others with ffmpeg to 16 kHz WAV. Warn before long files. Record file name, duration, language and engine.
- *YouTube URL:* extract the video ID (`watch?v=`, `youtu.be/`, `m.youtube.com`). List available subtitles first; prefer manual subtitles over auto-generated ones. Pick the user's language, else the video's own. Pull metadata (title, channel, upload date, duration). Strip VTT timing and the line-doubling of auto captions; keep speaker labels if present.
- *No subtitles:* say so, write a metadata stub if a vault note was asked for, and offer the audio route (download audio, transcribe locally) with consent.
- *Notes, commits, tickets:* collect them. For a standup, read the last working day of `git log --author`, tickets moved to done or in progress, recent daily notes and completed tasks (`- [x]`), and the day's calendar; degrade gracefully when a source is unavailable.
*Exit:* a source text exists and its provenance (engine, subtitle source manual or auto, data sources reached) is recorded.

**Step 3: Separate and extract.** Split the text into topics discussed, decisions, actions, open questions and numbers. Check each candidate decision against principle 2 and each action against principle 3.
*Exit:* every decision and action traces to a line of the source.

**Step 4: Write in the reader's shape.** Use the pattern for the output type (Situational Patterns). Default lengths: minutes are short and decision-focused; a reference summary of a lecture or talk is detailed, section by section; bullets follow the user's requested density.
*Exit:* the output matches its template, and every "to confirm" is listed under open questions.

**Step 5: File it.**
- Use the workspace's existing convention. Without one: meeting reports in `notes/YYYY-MM-DD-minutes-<topic>.md` (or the project's `notes/` folder); vault ingests in `External Inputs/YouTube/<channel-slug>/<YYYY-MM-DD>-<video-slug>.md`; one-off transcripts dated so they do not overwrite.
- Append every decision to the decision log (pattern below) with the report as its reference.
- In a session with no file system, deliver the text in the answer and say it is not saved.
*Exit:* the file path is reported, or the user is told plainly nothing was saved.

**Step 6: Quality check and report.** Before delivering: every decision is in the log; every action has an owner and date or "to confirm"; no secret or customer identity appears; nothing appears that was not in the input. Report the path, source provenance (engine or subtitle source, language, word count) and open questions.
*Exit:* the checks pass and the report names what is still to confirm.

## Situational Patterns

| Situation | Pattern | Notes |
|---|---|---|
| Meeting minutes | Title, date, attendees (roles or first names; third parties by organisation; customers by reference), purpose in one line; then Topics discussed, Decisions, Actions table (action, owner, due, status), Open questions (with who must answer), Next meeting | Not a transcript. Decisions also go to the decision log |
| Recording to report | Metadata table (file, duration, language, speakers, engine and model), then the minutes pattern, then the transcript or a link to it | Keep the raw transcript and the processed minutes as separate files |
| Video summary for reference | Header (title, channel, duration, URL, date), executive synthesis, section-by-section detail, key insights, concepts and terms, resources mentioned, conclusion | Offer: summary only, summary plus transcript, or transcript only |
| Video into a vault | Frontmatter: `type: external-input`, `source`, `video_id`, `url`, `channel`, `title`, `upload_date`, `duration_seconds`, `language`, `subtitle_source` (manual, auto or whisper), `word_count`, `ingested_at`; body is clean prose, `**Speaker:**` per turn when labelled | Idempotent: the same URL rewrites the same file, never a duplicate. One video per run |
| Capture seeds | When the transcript names a decision, framework, principle, playbook or anti-pattern, add a short stub that links back to the source note | Seeds are leads for later writing, not conclusions |
| Decision entry | `## YYYY-MM-DD — <short title>` then Decision, Reason (facts with their source, or marked hypothesis), Options rejected (with why), Decided by, Review date (or none), References | Append at the end; create the log with a one-line header if absent. Log the user's decisions without asking; never log your own proposals until accepted |
| Changing a decision | New entry starting "Replaces the decision of YYYY-MM-DD <title>"; add one line `Replaced on: YYYY-MM-DD` to the old entry | That one line is the only change allowed to an old entry |
| About to reopen a settled question | Search the logs, quote the entry, and ask what new fact, cost change or reached review date justifies reopening | Do not reargue without one. Raise a passed review date once, at the next relevant task |
| Async standup | Yesterday (delivered value, linked to ticket or PR), Today (next work with ticket), Blockers (what is needed and from whom) | Group commits by ticket or feature area; prefer "shipped X" to "worked on X"; impact only when it is known and sourced |
| Bullet restructuring | `-` bullets only, two-space indent per level, one idea per line, parent bullets group related ideas, long sentences split; levels lite, full (default), ultra | Keep meaning; do not invent structure. Drop bullet-only mode when a higher instruction needs prose, a table, code or JSON |
| Batch of recordings | Process each file, report one line per file (name, result), then a combined list of files written | Stop and report on the first file that fails validation |

## Conflicts & Rulings

| Conflict | Position A | Position B | Ruling | Why |
|---|---|---|---|---|
| How decisions and actions are found | `audio-transcriber`: extract by keywords such as "should", "will", "decided", "agreed" | `meeting-minutes`: only a clear agreement is a decision; never invent an owner or a date | Keywords may flag candidates; each is kept only if the source shows agreement, and owners and dates come from the text or read "to confirm" | Keyword extraction turns suggestions into false decisions and assigns owners nobody agreed to |
| Summary length | `youtube-summarizer`: comprehensive and verbose, completeness over brevity | `bulletmind`: compress, remove filler, short bullets; `meeting-minutes`: not a transcript | Length follows the output type: minutes short, reference summaries detailed, bullets at the requested level | Each member is right for its own output; one global rule would break the others |
| Subtitle source and language | `youtube-summarizer`: `youtube-transcript-api`, prefer Portuguese then English | `ingest-youtube`: `yt-dlp --list-subs`, manual over auto, English then Spanish | List subtitles first, prefer manual over auto, choose the user's language else the video's own; use whichever tool is installed | Hard-coded language defaults reflect the authors, not the user; manual subtitles keep punctuation and speaker labels |
| No transcript available | `youtube-summarizer`: report the error and stop | `ingest-youtube`: write a metadata stub and suggest a local transcription fallback | Report it; write a stub when a vault note was requested; offer the audio route with consent | A stub keeps the source findable; stopping silently loses it |
| Missing dependencies | `audio-transcriber`: offer to run its install script after one confirmation | `ingest-youtube`: exit with install instructions | Show the exact install command and ask; run nothing until the user agrees | Installing software changes the user's machine; member scripts are unreviewed |
| Where the summarising runs | `audio-transcriber`: pipe the transcript to `claude -` or `gh copilot`, after auto-improving the prompt | `meeting-minutes`: the agent writes the report in session | Summarise in session; send a transcript to another tool or service only with consent | Transcripts often hold personal and confidential content |
| Names of people | `audio-transcriber`: list participants from speaker identification | `meeting-minutes`: team by role or first name, customers by file number only | Team members by role or first name; third parties by organisation; customers by reference; diarised speakers stay numbered until confirmed | Diarisation labels are guesses, and customer identity does not belong in notes |
| After the report | `audio-transcriber`: next step is to share the report with participants | `meeting-minutes`: do not send; offer an e-mail version | Do not send; offer a short version for the user to send | Sending is outward-facing and irreversible |
| Re-running on the same source | `audio-transcriber`: timestamped file names so nothing is overwritten | `ingest-youtube`: the same URL overwrites the same vault file | Vault ingests are idempotent; one-off transcripts and reports are dated; check before overwriting a file the user has edited | Idempotency prevents duplicates in a vault; dated names protect one-off work |

Removed while merging: `audio-transcriber`'s unmeasured speed and memory claims for Faster-Whisper, its sample processing times and its dependency on a `prompt-engineer` skill; `youtube-summarizer`'s progress gauges and status boxes; the standup playbook's sample impact figure ("affecting 20% of users") and "percentage complete" progress fields, replaced by "impact only when known and sourced".

## Reference Layer (On-Demand Manuals & Scripts)

Member scripts are unreviewed: read them before running, and run them only with the user's consent.

| Need | Repo Path | Kind |
|---|---|---|
| Local audio transcription script | `skills/3. Data-AI/LLM-NLP/audio-transcriber/scripts/transcribe.py` | script |
| Transcription dependency installer | `skills/3. Data-AI/LLM-NLP/audio-transcriber/scripts/install-requirements.sh` | script |
| Transcription engines compared (claims unmeasured) | `skills/3. Data-AI/LLM-NLP/audio-transcriber/references/tools-comparison.md` | manual |
| Example transcription run | `skills/3. Data-AI/LLM-NLP/audio-transcriber/examples/basic-transcription.sh` | script |
| YouTube transcript extraction | `skills/5. General/Other/youtube-summarizer/scripts/extract-transcript.py` | script |
| YouTube to vault ingest (yt-dlp) | `skills/5. General/Other/ingest-youtube/ingest.py` | script |
| Bullet output examples by level | `skills/5. General/Other/bulletmind/EXAMPLES.md` | manual |
| Standup data-source queries and formats | `skills/3. Data-AI/Other/team-collaboration-standup-notes/resources/implementation-playbook.md` | manual |
| Original French templates (compte rendu, registre des décisions) | `skills/5. General/Productivity/meeting-minutes/SKILL.md` | manual |

Every other skill assigned to this domain is listed in `REFERENCES.md` in this folder.

## Credits & Licences

This skill is an adaptation: text from the members below was rewritten, reordered and merged, and conflicting advice was ruled on above. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) for the merged text, and MIT for the parts derived from MIT members, whose copyright and permission notices are in `NOTICE.md` in this folder.

| Member Slug | Repo Path | Licence | Attribution (from the ledger) | Role |
|---|---|---|---|---|
| `audio-transcriber` | `skills/3. Data-AI/LLM-NLP/audio-transcriber` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `youtube-summarizer` | `skills/5. General/Other/youtube-summarizer` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `ingest-youtube` | `skills/5. General/Other/ingest-youtube` | MIT | community (frontmatter names upstream adelaidasofia/ai-brain-starter) | merged |
| `meeting-minutes` | `skills/5. General/Productivity/meeting-minutes` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `decision-log` | `skills/1. Architecture/Decision Making/decision-log` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `bulletmind` | `skills/5. General/Other/bulletmind` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
| `team-collaboration-standup-notes` | `skills/3. Data-AI/Other/team-collaboration-standup-notes` | CC BY 4.0 | Agentic Awesome Skills by sickn33, https://github.com/sickn33/agentic-awesome-skills | merged |
