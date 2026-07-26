# FTD-Core v2-M1 experimental: stability report

No adjudication was executed. Metrics compare only shared IDs. `partition_hash_equal` in M0/M1 rows tests causal invariance; perturbation rows are expected to differ from their baseline.

| condition | seed | comparison | shared_ids | assigned_abstained_change_percent | assigned_set_jaccard | abstention_cause_stability | assigned_partition_ari | coassignment_pair_jaccard | same_community_proportion | partition_hash_equal |
|---|---|---|---|---|---|---|---|---|---|---|
| seed_only | 42 | m0_vs_m1 | 3742 | 0.400855 | 0.993354 | 0.995991 | 1.000000 | 0.990105 | 1.000000 | True |
| edge_drop_05 | 42 | m0_vs_m1 | 3742 | 0.400855 | 0.993295 | 0.995991 | 1.000000 | 0.992511 | 1.000000 | True |
| edge_drop_05 | 42 | m0_perturbed_vs_seed_baseline | 3742 | 3.153394 | 0.948494 | 0.968199 | 0.894376 | 0.715802 | 0.515500 | False |
| edge_drop_05 | 42 | m1_perturbed_vs_seed_baseline | 3742 | 3.046499 | 0.950521 | 0.969535 | 0.894042 | 0.718134 | 0.515500 | False |
| document_drop_10 | 42 | m0_vs_m1 | 3368 | 0.415677 | 0.992965 | 0.995843 | 1.000000 | 0.988638 | 1.000000 | True |
| document_drop_10 | 42 | m0_perturbed_vs_seed_baseline | 3368 | 2.701900 | 0.955458 | 0.972684 | 0.930759 | 0.817485 | 0.440914 | False |
| document_drop_10 | 42 | m1_perturbed_vs_seed_baseline | 3368 | 2.464371 | 0.959571 | 0.975356 | 0.927614 | 0.818220 | 0.440914 | False |
| seed_only | 123 | m0_vs_m1 | 3742 | 0.400855 | 0.993351 | 0.995991 | 1.000000 | 0.989778 | 1.000000 | True |
| edge_drop_05 | 123 | m0_vs_m1 | 3742 | 0.374131 | 0.993750 | 0.996259 | 1.000000 | 0.990806 | 1.000000 | True |
| edge_drop_05 | 123 | m0_perturbed_vs_seed_baseline | 3742 | 0.828434 | 0.986216 | 0.991448 | 0.970546 | 0.919334 | 0.498129 | False |
| edge_drop_05 | 123 | m1_perturbed_vs_seed_baseline | 3742 | 0.855158 | 0.985866 | 0.991448 | 0.970608 | 0.918409 | 0.498129 | False |
| document_drop_10 | 123 | m0_vs_m1 | 3368 | 0.475059 | 0.991816 | 0.995249 | 1.000000 | 0.985576 | 1.000000 | True |
| document_drop_10 | 123 | m0_perturbed_vs_seed_baseline | 3368 | 3.087886 | 0.948566 | 0.967933 | 0.910520 | 0.794235 | 0.449228 | False |
| document_drop_10 | 123 | m1_perturbed_vs_seed_baseline | 3368 | 3.058195 | 0.949435 | 0.969418 | 0.908246 | 0.792026 | 0.449228 | False |
| seed_only | 2024 | m0_vs_m1 | 3742 | 0.427579 | 0.992892 | 0.995724 | 1.000000 | 0.988873 | 1.000000 | True |
| edge_drop_05 | 2024 | m0_vs_m1 | 3742 | 0.374131 | 0.993725 | 0.996259 | 1.000000 | 0.990486 | 1.000000 | True |
| edge_drop_05 | 2024 | m0_perturbed_vs_seed_baseline | 3742 | 1.229289 | 0.979546 | 0.987173 | 0.948215 | 0.871801 | 0.486371 | False |
| edge_drop_05 | 2024 | m1_perturbed_vs_seed_baseline | 3742 | 1.229289 | 0.979682 | 0.987707 | 0.948472 | 0.872671 | 0.486371 | False |
| document_drop_10 | 2024 | m0_vs_m1 | 3368 | 0.445368 | 0.992500 | 0.995546 | 1.000000 | 0.986087 | 1.000000 | True |
| document_drop_10 | 2024 | m0_perturbed_vs_seed_baseline | 3368 | 2.494062 | 0.959004 | 0.974466 | 0.929101 | 0.821480 | 0.427553 | False |
| document_drop_10 | 2024 | m1_perturbed_vs_seed_baseline | 3368 | 2.345606 | 0.961669 | 0.976544 | 0.926834 | 0.822968 | 0.427553 | False |

Document-drop was feasible without changing candidate generation or scoring: IDs and already-generated incident links were removed together, preserving canonical order among retained IDs.

ARI is reported only for partitions among documents assigned in both compared runs. It is not used as the sole stability metric.
