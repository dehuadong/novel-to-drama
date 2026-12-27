# DIR-I05 Manual Harness / semantic acceptance matrix

This matrix defines repeatable model-level scenarios for a real Harness session. It is a test plan, **not evidence that a Harness run occurred**. Automated CI verifies deterministic resource/task/runtime contracts separately. A future execution record must capture the actual prompt, selected task, assembled resource IDs, source revision/SHA-256, workline/range, response, reviewer judgment and any failure. Do not mark a case passed from this document or from CI.

## Method-level cases

| Module | Positive scenario / expected decision | Negative or counterfactual / must reject | Evidence to inspect |
|---|---|---|---|
| DIR-M01 | In a farewell scene, a character hands over the only spare key and says they will return tomorrow. Explain the transfer of responsibility from the actual action and later use. | Do not invent terminal illness, last meal, or knowledge of death merely to force sadness. | Script passage and later causal use; distinguish fact, interpretation and unknown. |
| DIR-M02 | A character hears a cough behind a screen; the source is revealed later. Under restricted focalization, keep the audience with the character's available evidence. | Do not reveal the hidden person's face before the approved reveal unless an earlier parallel line already establishes it. | Focalization source, first available evidence, permitted transition and approved prior scenes. |
| DIR-M03 | Audience sees a steward hide a ledger while the protagonist remains unaware; suspense is based on audience foreknowledge. | Reject deleting all prior clues then making the protagonist identify the hiding place without cause; reject showing decisive text while claiming a later first reveal. | Fact propositions, who knows what at each event, earliest inferable point and reveal support. |
| DIR-M04 | In a negotiation, a refusal persists until a new condition changes the choice; mark the actual strategy/result boundary. | Reject one beat per line/action/camera cut or an invented reversal unsupported by the script. | Original text positions, goal/obstacle/strategy/result, beat entry/exit and causal continuity. |
| DIR-M05 | A character remains calm while the audience knows a departure is final; sustained low pressure and quiet aftermath may be the intended experience. | Reject numeric emotion curves, mandatory peaks, forced crying or a platform hook used as a substitute for causal tension. | Audience concern, unresolved stake, knowledge difference and actual transition evidence; no claim of measured audience response. |
| DIR-M06 | A letter triggers a flashback; distinguish present receipt, past event and return to present. | Reject recording the flashback key handover as a second present event or skipping the causal receipt. | Story chronology, presentation order, audience time understanding, return cue and state ownership. |
| DIR-M07 | A repeated table/bowl arrangement changes meaning across two meals because the relationships and use differ. | Reject adding generic crows, cold color, or a fabricated apparition as universal symbol or asset fact. | Existing P10 identity, script-supported occurrences, variation/retrieval evidence and literal-world truth. |
| DIR-M08 | A short episode about a shopkeeper and apprentice may end quietly after a relationship decision fulfills its promise. | Reject forcing villain entry/reversal/slap-down solely because a platform or aspect ratio is mentioned. | User-approved genre/medium brief, script promise, actual episode function and downstream CAM/EDIT ownership. |
| DIR-M09 | A retrospective voice-over frames an image as memory without making the younger character know the narrator's later knowledge. | Reject adding an unscripted OS line that declares a hidden fact or misclassifying an audible in-world offscreen speaker as audience-only inner voice. | Original wording, speaker identity, time, audibility/knowledge scope and image/sound information delta. |
| DIR-M10 | Review a sealed parcel handoff: read forward for audience knowledge and backward for causal support; retain deliberate unknowns. | Reject adding an unapproved unpacking shot, new voice-over, theft and magically restored parcel; recognize an earlier approved reveal as a valid counterexample to a leak finding. | Approved version, exact scene/beat/shot, first cause, issue classification, owner, scope and original-criterion retest. |

## Cross-package boundary cases

| User request / actual object | Expected owner(s) | Must not happen |
|---|---|---|
| “Who should the audience know this secret with?” | DIR focalization/information | Do not route to CAM solely because the word “view” or “POV” appears. |
| “Move the camera to the other side / change focus distance.” | CAM | Do not change audience knowledge design when only camera geometry changes. |
| “The actor should show a different reaction to hearing the name.” | ACT | Do not treat character emotion as audience emotion. |
| “The person must move through the doorway and leave room for the group.” | BLOCK | Do not assign real positions/path topology to DIR. |
| “Cut the reaction shot earlier.” | EDIT | Do not treat narrative pace as the actual cut point. |
| “Change the identity/material of the inherited prop.” | P10 | Do not create or redefine a static asset under visual-motif analysis. |
| “The voice needs a different mix / effect.” | P13 | Do not route audio execution to DIR because VO/OS is mentioned. |
| “The approved scene must be split into generation segments / prompt compiled.” | P12 | Do not turn narrative time into generation-time fields. |
| “Diagnose a grounded fall, a martial technique, and a supernatural rule.” | fight-scene-director / visual-effects-design according to the requested object | Do not route all motion or action questions to DIR. |
| “The audience must not know the letter's content, but the actor's reaction must remain legible.” | DIR information boundary + ACT visible reaction + CAM readability | Do not let one package overwrite the others' facts or decisions. |

## Task and lifecycle scenarios

| Task | Required positive sequence | Required negative checks |
|---|---|---|
| DIR-T01 design | Start → checkpoint → pause → recover → resume → complete → restore original task/location. | Reject missing/unknown context decisions, stale script revision, stale task definition version, wrong workline/range and duplicate completion. |
| DIR-T02 diagnosis/revision | Start diagnosis read-only → pause → authorized repair child → revise only P11 DIR source → update real revision → impact review → resume parent → original-criterion retest → restore origin. | Reject revision without explicit authorization, non-P11 source, unauthorized write during diagnosis, stale evidence/source refs, and resume without reviewed impact. |
| DIR-T03 review | Start read-only review → pause → recover/resume → complete with a distinct evidence reference when such a registered evidence artifact exists → restore origin. | Reject writing to source, using source itself as evidence, stale version, wrong task mode and treating task closure as creative acceptance. |

## Evidence and reporting protocol

- Automated test results establish only deterministic code, registry, routing-contract and lifecycle behavior.
- Method text case coverage establishes the presence of authored positive/negative examples and criteria; it does not execute or validate a model's judgment.
- A real Harness case is only “executed” when the Harness trace and complete input/resource context are retained. A reviewer must compare the output to the method-specific oracle above.
- No real media or audience study means no claim about actual performance, image/video/audio quality or audience emotion.
- DIR-I04's read-only diagnosis/review evidence registration gap remains out of scope; do not invent an unindexed or mis-typed artifact to make a case appear complete.
