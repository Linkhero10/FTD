# Cross-replication: HEBRA v1 reviewed from FTD-Core

Date: 2026-07-22  
Mode: read-only methodological replication after the FTD-Core v1 performance lock.  
Competitor commit reviewed: `cf5ab5e` plus its explicitly uncommitted postcompetition adjudication layer.  
No ensemble was designed or executed. No FTD or HEBRA code, parameters, references, thresholds or clustering were modified.

## 1. Faithful reconstruction of HEBRA

### Inputs and referents

HEBRA uses the same 3,742-document corpus and aligned 1,024-dimensional embeddings as FTD. It resolves 3,725 dates. Its process identity is built from three typed referents:

- object: `llm_project_name`;
- territory: `llm_main_conflict_place_name`, falling back to `geo_comuna` or `geo_region`;
- actors: `llm_demandant_actor_name` and `llm_demanded_actor_name`.

F1v2 lowercases/deaccents strings and merges only parenthesized acronyms that match initials. It does not perform substantive entity resolution. The resulting table has 14,089 rows, 1,416 objects, 812 territories and 4,614 actors. Reported coverage is 99.97% with at least one component and 99.44% with at least two.

The model has no LLM call at runtime, but its principal referents are upstream LLM-derived data. This distinction is essential for reproducibility and transfer claims.

### Graph and thread construction

Candidate pairs are generated through an inverted referent index. A shared referent is mandatory. Referents occurring in more than 400 documents are excluded as hubs. Typed overlap is:

`s_ref = .5*object + .3*territory + .2*actor`

Each shared value is weighted by normalized IDF. Final edge weight is:

`w = .7*s_ref + .3*cosine_embedding`

Rules for the selected L2 configuration:

- `dt <= 365`: accept when `w >= .45`;
- `365 < dt <= 1095`: accept when `s_ref >= .5` and `w >= .45`;
- `dt > 1095`: reject.

The threshold is selected from `.35/.45/.55` as the smallest value whose largest connected component is at most 30% of dated documents. Connected components are the threads; only components with at least three documents are reported.

Selected output: 9,981 edges, 178 threads with at least three documents, 1,853 assigned documents, 49.74% coverage, median thread size 4, maximum 170, and 1,538 singletons.

### Evaluation

- Conditioned temporal null: 200 randomized pseudo-thread corpora. Embedding coherence is significant for 138/178 threads; short duration for 37/178; latency/reappearance for 0/178.
- Perturbations: document drop 10% x20 gives pair agreement .941; date jitter +/-7 days x20 gives .990; four threads are fragile.
- External title-token gold: HEBRA purity .278 and coverage .475, but absolute recall is low and the gold is explicitly noisy.
- External blind AI adjudication, not human validation: among 110 accepted edges, 88 are `mismo_proceso`, 21 `relacionado`, zero `no_relacionado`, one indeterminate. Strict precision is 80.7% among determinate items. Near-threshold rejected pairs contain 18/27 strict identities. Among isolated documents, 11/13 determinate documents belong to a process.

## 2. Three aspects where HEBRA exceeds FTD-Core v1

1. **Typed, rarity-aware evidence.** HEBRA distinguishes object, territory and actor and discounts ubiquitous referents with IDF. FTD's literal named/place channels are nearly universal and include generic residues; HEBRA provides a more interpretable reason for each edge.
2. **Stronger evaluation design.** Its 240-item sealed sample separates accepted-edge quintiles, long links, accepted/rejected threshold borders, two hard-negative types, candidate false negatives and explicit isolated documents. FTD used only 60 pairs and cannot estimate document-level correct isolation.
3. **Better falsification machinery.** HEBRA includes a conditioned temporal null, embedding-only/referent-only/no-long ablations, date jitter, 10% document drop and fragile-thread reporting. FTD's perturbations are narrower and do not test a temporal null.

## 3. Three methodological weaknesses or risks

1. **Hidden dependence on upstream LLM labels.** The hard identity gate is constructed from `llm_*` project, place and actor fields. Their near-total coverage is not independent evidence of correctness. Errors are correlated across graph construction and audit, and transfer to another domain requires a new extraction system.
2. **Hard-gate fragmentation.** Exact referent overlap plus connected components and `tau=.45` favors precision but discards valid lexical/entity variants. The external adjudication observes 18 strict identities among 27 determinate near-threshold rejections and 11 process members among 13 determinate isolated documents. Median thread size 4 and 1,538 singletons reinforce this diagnosis.
3. **Postcompetition integrity discrepancy.** `V1_PERFORMANCE_FINAL_2026_07_22.md` reports L30 as 27/3 and U30 as 24/5/1, while the raw adjudication and `f4b_v1_performance.json` give L30 24/6 and U30 27/2/1. The report also states confidence 120/73/47, versus the raw 160/62/18. The manifest is modified and uncommitted; it includes a stale self-hash (`35af...` listed versus current `a988...`). Machine-readable evidence is used here, not the contradictory prose.

Additional limitation: significant embedding coherence does not itself prove process identity, and the predeclared latency/reappearance claim failed completely.

## 4. FTD errors HEBRA could resolve

- The FTD false positive joining Fundicion Ventanas and AES Andes Ventanas II could be separated by typed object/actor referents.
- Rare project and actor anchors could reconnect some FTD boundary fragmentations where vocabulary changes but the named process persists.
- IDF weighting could reduce the effect of generic place/name signatures and make edge evidence more discriminating.
- HEBRA's explicit isolated-document protocol would resolve FTD's current inability to estimate `aislado_correcto` versus `pertenece_a_un_proceso`.

## 5. Errors HEBRA would introduce into FTD

- More false negatives when upstream extraction changes aliases, omits an actor/project or uses different granularities.
- More singletons and fragmented short threads due to the hard shared-referent gate.
- Correlated LLM extraction bias and weaker domain portability.
- Transitive connected-component chains can still merge distinct episodes through a sequence of locally plausible shared referents, without FTD's membership-margin abstention.

## 6. One component worth adopting

**Adopt the rarity-aware IDF weighting of shared evidence**, applied to FTD's existing observable signature channels. This is a scoring principle, not adoption of HEBRA's upstream LLM fields or connected-component architecture. It directly addresses generic signatures while preserving auditable spans.

## 7. One component to reject

**Reject the hard rule `shared referent required`.** It makes extraction recall a prerequisite for process recall and is already associated with severe near-threshold fragmentation and overabstention. Referent evidence may strengthen or rescue an edge; it must not be the only route to one.

## 8. Minimal and falsifiable v2 proposal

Proposed name: `FTD-Core v2-IDF`, not implemented.

Single model change: replace unweighted named/place overlap contributions with normalized IDF-weighted overlap over the same literal evidence spans. Keep embeddings, temporal windows, graph mechanism, abstention rules and all other v1 components unchanged. Do not import `llm_*` referents.

Evaluation must use a new sealed paired set, created before either v1 or v2 outputs are revealed:

- 40 accepted/internal pairs;
- 40 cross-trajectory boundary pairs;
- 40 abstention rescue candidates;
- 40 isolated documents with explicit `aislado_correcto | pertenece_a_un_proceso | indeterminado` labels.

Primary positive remains only `mismo_proceso`; `relacionado` is separate; indeterminate is excluded primarily and counted as error in sensitivity. Compare v1 and v2 on identical items with paired differences and bootstrap/Wilson intervals.

Pass conditions, jointly required:

1. strict internal identity is noninferior to v1 by at most 5 percentage points;
2. related/no-related mixing does not increase by more than 5 points;
3. strict overabstention decreases by at least 15 points;
4. fragmentation does not increase;
5. perturbation ARI remains at least .85.

Failure of any gate keeps v1. The burned 60-item v1 adjudication is diagnostic only and cannot be used to claim v2 improvement.

## 9. Decision conditions

| Decision | Required evidence on a new common sealed set |
|---|---|
| Maintain FTD | FTD retains higher strict identity or lower mixing, and HEBRA does not produce a material reduction in fragmentation/overabstention. |
| Adopt HEBRA | HEBRA achieves higher strict identity and materially lower fragmentation/overabstention, its referent extraction is independently audited, and the upstream LLM/domain dependency is acceptable. |
| Combine later | Errors are demonstrably complementary and a preregistered IDF evidence layer improves paired outcomes without precision loss. This authorizes a future experiment, not an ensemble now. |
| Discard both | Neither reaches acceptable strict identity plus coverage, both remain severely overabstaining, or results fail independent human review/transfer on the new domain. |

## 10. Evidence hashes

- Proposal: `3744458d40b10bf5e271772a8fe09c3d784ebdb838b24549c03e72f733e67972`
- F4 report: `7210592a59325e9fcb8c4d798bf4549242395059e35f4b3d954b4be7bb4953ae`
- Selected summary: `47adc826f3c55dcb82c0afd1dcc17612585c7385f35e8fd1302981b6234f8e7c`
- Machine performance JSON: `512fbbb83caae4dc604b35cb39e631ac0099f804dbce906b5288b61ea8c33a57`
- F1v2 normalization script: `ab53385d4e9a7d5f22588c946de393cf4977c2d64eb8d37b6ecffbbe74544937`
- Thread builder: `4b8d0248467be6b5d8e07b3493783536de0d428934e4737ca5a37b010f0cbc78`
- Blind-sample builder: `e9fd97e4bff07a48ba6d797713af2f734692de0b281cd24f6ee48882b54ea87a`
