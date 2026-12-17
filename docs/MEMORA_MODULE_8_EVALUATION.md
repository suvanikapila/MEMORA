# MEMORA — Module 8 evaluation report

**Evaluation date:** 17 December 2026  
**Project:** Personal AI Memory and Action System  
**Scope:** Development-stage research evaluation, not a production certification.

This report consolidates the benchmark outputs supplied by the developer during Module 8. Unless noted, the numbers are from the reported local experiments and have not been independently rerun by the reviewer. The benchmarks use controlled synthetic data. Final integration and deployment are separate Module 9 activities.

## 1. Classification (8A)

The deployed prototype uses calibrated logistic regression (sigmoid calibration), model version 1.0.0, six categories, confidence cutoff 0.30 and margin cutoff 0.15. The synthetic development set has 600 samples across 180 groups; the held-out synthetic benchmark has 120 samples across 60 groups. Real-world validation has not been completed.

| Offline held-out metric | Value |
|---|---:|
| Accuracy | 70.00% |
| Macro F1 | 0.7108 |
| Macro precision | 0.8170 |
| Macro recall | 0.7000 |
| ROC AUC (macro OVR) | 0.9458 |
| Expected calibration error | 0.1305 |
| Coverage | 90.00% |
| Selective accuracy | 75.93% |

Grouped development CV macro F1 was 0.7621 for logistic regression, 0.7526 for linear SVM, 0.7487 for naive Bayes and 0.5801 for SVD + linear SVM. The PyTorch MLP attained held-out macro F1 0.6262 and accuracy 59.17%. Logistic regression achieved training macro F1 1.0; the development CV gap of about 0.238 indicates overfitting risk. The challenge abstention rate was 50%.

**Runtime evaluation:** 108 classified, 12 abstained, zero final failures; 82 correct and 26 incorrect among accepted predictions. Overall correct rate 68.33%, selective accuracy 75.93%, runtime macro F1 0.7194. Mean runtime latency 6.61 ms, P95 9.818 ms, model loading 191.34 ms. The separate six-example inference microbenchmark reported mean 1.813 ms over 600 predictions; it is not the same workload.

Model SHA-256: `a4ae44caec4113607e594219131e8b242aae75994599ffae32f0176d22d41f96`.

Evidence: `final_benchmark_metrics.csv`, `final_model_comparison.csv`, `runtime_classifier_metrics.json`, `dl_vs_classical_ml.csv`.

## 2. Retrieval (8B)

100 synthetic documents, 50 queries: 40 positive (20 single relevant document and 20 multi-document queries) and 10 negative. The evaluation used production retrieval components with shared cached query/document embeddings. The ranking metrics below are at K=3 with similarity threshold 0.65; latency reflects the retrieval operation for the top-10 ranking, not a separately timed top-3 search.

| Mode | P@3 | R@3 | MRR@3 | nDCG@3 | Negative rejection | Mean latency (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Semantic | .483 | .950 | .779 | .821 | 100% | 255.01 |
| Hybrid (RRF) | .500 | 1.000 | .983 | .985 | 60% | 439.50 |
| Hybrid + reranker | .483 | .950 | .938 | .941 | 60% | 578.70 |

Hybrid without reranking performed best on the tested positive queries; reranking was not an improvement in this experiment. Semantic negative rejection was stronger because hybrid lexical candidates can bypass the semantic threshold. Positive metrics were unchanged in the threshold 0.0 run; its negative rejection numbers were not supplied for this report. Cached latency excludes external embedding generation. These results suggest a candidate configuration, not an unconditional production default change.

Evidence: `retrieval_metrics.csv`, `retrieval_comparison.json`, `retrieval_metrics_threshold_0.0.csv`.

## 3. Retrieval-augmented generation (8C)

20 cases per mode: 10 positive and 10 negative; 60 total evaluations. Top K=3, similarity threshold 0.65. Results were completed with retry/checkpoint recovery.

| Mode | Positive fact accuracy | Negative abstention | Overall case success | Citation ID validity | Evidence coverage |
|---|---:|---:|---:|---:|---:|
| Semantic | 90% | 100% | 95% | 100% | 90% |
| Hybrid | 100% | 100% | 100% | 100% | 100% |
| Hybrid + reranker | 100% | 100% | 100% | 100% | 100% |

Across all modes: 59/60 correct under benchmark criteria, 29/30 positive facts correct by case, 30/30 negative queries abstained, zero final failed requests. Mean total latency was 1120.79, 2646.69 and 2098.19 ms respectively; external generation variability and differing answer/abstention mixes limit timing comparisons.

**AI-assisted grounding audit:** All 29 supplied answered cases were inspected against their cited excerpts: semantic 9/9, hybrid 10/10, reranked 10/10. All were correct for the requested dates and/or delivery addresses and all substantive claims were supported by the assigned citations. The semantic Q01-A abstention was not in the answered-case audit. No unsupported negative answers occurred in this finite benchmark. This is not proof of universal hallucination-free behavior. Human review columns remain unfilled; the accompanying separate CSV explicitly identifies the AI reviewer. Independent human validation remains future work.

Evidence: `rag_comparison.json`, `rag_predictions.csv`, `rag_human_review.csv`, `rag_ai_assisted_review.csv`.

## 4. Agent intelligence (8D)

Primary model Gemini 3.5 Flash-Lite; logged fallback Gemini 3.1 Flash-Lite was used. Structured output validation and simulated routing were evaluated without executing external actions.

| Measure | Result |
|---|---:|
| Intent classification and routing | 32/32 each |
| Macro precision, recall and F1 | 1.00 each |
| Planning case success | 14/14 |
| Action field checks | 86/86 |
| Clarification cases | 2/2 |
| Unsupported operations | 3/3 |
| Approval-policy checks | 14/14 |
| Consent tests | 2/2 |
| External actions executed | 0 |

Intent latency mean/P95: 2161.465/8404.859 ms. Planning latency mean/P95: 2609.369/6684.752 ms. Retry/fallback recovered temporary 503 errors. Planner cases used ground-truth intent, so the planning score is an isolated component measure rather than an end-to-end joint accuracy.

Evidence: `agent_evaluation_metrics.json`, `agent_detailed_results.json`.

## 5. Automation and priority (8E)

| Experiment | Result |
|---|---:|
| Temporal extraction | 20/20 after retry |
| Initial extraction availability | 17/20 successful (three 503 failures) |
| Negative temporal rejection | 4/4 |
| Evidence-span validity | 100% |
| Reminder time rules | 8/8 |
| Rule-based task priority | 18/18 (including 3 ranking cases) |
| Reminder lifecycle unit tests | 25/25 |

Final extraction mean latency 3423.111 ms, P95 12873.076 ms; checkpoints reused successful responses. Priority mean test latency 0.9365 ms includes assertion overhead. Temporal extraction checks dates/times and evidence spans, not complete semantic extraction quality. Priority is deterministic rule compliance, not validated human usefulness. Reminder time checks used a controlled clock, and lifecycle tests mocked database sessions.

Evidence: `automation_evaluation_metrics.json`, `task_priority_metrics.json`, `reminder_time_predictions.csv`, final regression XML.

## 6. API performance (8F)

Windows, Python 3.11.9, Intel processor (reported identifier Family 6 Model 140). Six read endpoints, 10 measured requests per scenario per endpoint, sequential and three-worker scenarios, plus separate warm-up requests. All 120 measured requests returned success. The benchmark account's exact populated-data volume was not recorded.

| Endpoint | Sequential mean (ms) | 3-worker mean (ms) | Sequential P95 (ms) | 3-worker P95 (ms) |
|---|---:|---:|---:|---:|
| Health | 6.585 | 14.366 | 8.223 | 20.188 |
| Memories | 1691.692 | 1242.129 | 2252.080 | 2327.832 |
| Conversations | 1377.780 | 464.284 | 2432.325 | 549.219 |
| Daily briefing | 1836.977 | 1155.518 | 2652.387 | 1679.326 |
| Reminders | 1176.380 | 1476.161 | 1949.415 | 2038.403 |
| Due reminders | 1821.433 | 639.352 | 2548.465 | 698.041 |

Observed throughput increased across endpoints, but fixed ordering, connection reuse, warm caches and database variation can affect measured differences. This is a light-load test, not a saturation or production-scale workload. Database-backed endpoints remain optimization candidates.

Evidence: `api_performance_metrics.json`, `api_performance_predictions.csv`.

## 7. Security and reliability (8G)

Dedicated regression suite: 286/286. Separate PostgreSQL runtime idempotency: 9/9; interrupted conversation recovery: 7/7. Tests cover authentication, authorization, structured action constraints, consent, context safety, replay, recovery, late response protection, streaming and reminder lifecycle as implemented by the suite. Runtime scripts used the benchmark account and temporary conversations, with AI calls intercepted where applicable. These are not penetration tests or formal security proofs.

Evidence: `security_reliability_results.xml`, `idempotency_runtime_results.txt`, `recovery_runtime_results.txt`.

## 8. Frontend optimization (8H)

Route and protected-layout lazy loading were implemented. Two verified optimization stages:

| Main entry chunk | Page lazy loading | Page + layout lazy loading |
|---|---:|---:|
| Minified size (kB, as displayed by Vite) | 549.01 | 395.20 |
| Gzipped size (kB) | 179.59 | 126.57 |

Entry chunk reduction: 28.02% minified, 29.52% gzipped. The final build completed successfully and the 500 kB warning was absent. The complete pre-lazy-loading baseline is saved in the local repository but its exact value was not provided for this report. Entry size is not aggregate initial network transfer; no browser load-time measurement was made. Developer reported successful manual verification after lazy loading.

Evidence: `frontend_bundle_before.txt`, `frontend_bundle_after.txt`.

## 9. Final regression and readiness (8I)

- Final backend regression: **489 passed**, as reported. The 286 dedicated tests and the 25 reminder unit tests are subsets of the full suite, not additive.
- Migration revision reported: 0013 (head).
- Frontend production build reported successful during 8H; final lint output and repeated build log were not provided for this report.
- Module 8 research evaluations completed at controlled synthetic/prototype scope, including AI-assisted answer grounding. Independent human grounding review, broader real-world corpus and higher-load validation are future work.
- Application is **not feature-complete**: Agent Actions, Integrations and Settings remain placeholder frontend routes, to be implemented in Module 9 before deployment.

## Conclusion

MEMORA combines a calibrated local classifier, semantic/hybrid retrieval, evidence-based RAG, approval-gated actions, persistent conversations, and deterministic reminder and prioritization features. Hybrid retrieval improved ranking on the controlled corpus; the hybrid RAG configurations answered the tested positive cases correctly and abstained on all tested negatives. Runtime and regression tests provide concrete evidence of tested reliability. Calibration/overfitting, lexical negative rejection, external API reliability, database latency, independent human grounding and broader evaluation remain relevant limitations. The work supports a research-oriented prototype and comparative evaluation, not a claim of a novel algorithm or universal correctness.
