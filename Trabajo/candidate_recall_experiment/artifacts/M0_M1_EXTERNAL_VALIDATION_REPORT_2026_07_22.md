# FTD-Core M0/M1 external validation

Date: 2026-07-22  
Status: closed provisional multi-AI validation; not human gold; not global FTD precision.

## Result

GPT-5.6 Thinking and Claude Sonnet 5 agreed on all 15 changed documents (agreement 100%; Cohen's kappa 1.00): 3 `asignacion_correcta` and 12 `asignacion_incorrecta`. Gemini is retained by hash as a historical artifact but excluded because its case justifications are visibly misaligned.

M1 incremental precision is **3/15 = 20.0%** (Wilson 95% CI: 7.0%-45.2%). It introduced 12 incorrect assignments, gained 15 assigned documents (0.401 coverage points), and changed the number of correct decisions by **-9** relative to retaining M0 abstention for these cases.

## Scope

This is a census of the 15 M0-to-M1 changes, not a random sample of FTD documents and not an estimate of global precision. Results by community, support, M0 margin and community size are stored in the JSON; small stratum counts preclude generalization.

## Methodological conclusion

M1 corrects the formal inconsistency whereby Louvain used retained edges but margin used all generated links. It also changes the margin scale radically: the all-document median moves from 0.092 to 0.607, and the mean from 0.055 to 0.419. The raw partition remains identical.

The correction is technically coherent but is **not validated as a production configuration**. M1 with `min_margin=.02` must not be promoted. M0 and M1 remain immutable historical artifacts.
