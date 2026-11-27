# RAG and Retrieval for OnMeeting

> **Scope update (2026-11-27).** Scope was refocused ([ADR-0007](../adr/0007-phase-a-scope-refocus.md)). Cross-meeting and document RAG with cited **text** answers remains P0. Current task reporting (§ 9) and shared voice audiences are removed or moved to Phase B, and the voice answer path is deferred (DEC-016). Findings below are kept as research history.

Technical Research Task 05 · Literature and documentation review

Public technical sources were accessed on **2026-11-26**. The architecture, model candidates, corpus size, and tuning parameters below are proposals. No providers were selected or called, and no benchmarks were run.

## 1. What RAG Does

A teammate asks, “Why did Project Atlas move its launch?” OnMeeting searches the meetings and documents the teammate may access, finds the relevant discussion and decision memo, and gives those passages to a language model. The model can then explain the reason and cite the transcript at 12:43 and the memo section. This is **retrieval-augmented generation (RAG)**. Retrieval finds candidate evidence. Generation uses it to compose the answer. The application is responsible for access checks, source resolution, and evidence verification. [Lewis et al., RAG](https://arxiv.org/abs/2005.11401).

| Approach | Where the facts come from | Best use in OnMeeting |
| --- | --- | --- |
| Direct prompting | User-supplied content and model parameters | Summarize a short authorized passage already in context. Putting recent meetings into the prompt manually becomes costly and hard to keep current. |
| RAG | Sources selected at query time and supplied as context | Answer over many changing meetings and documents, with inspectable citations. |
| Fine-tuning | Training examples update model parameters | Improve a repeatable behavior such as formatting. Updating access rights or correcting a meeting through model training is a poor fit for timely changes and traceable evidence. |

RAG can improve access to fresh, attributable sources and reduce prompt size. It still misses facts if parsing or retrieval fails. Stale indexes, poor timestamps, and plausible unsupported text can make a cited answer misleading. A citation must actually support its claim. Current task status requires a separate structured read.

## 2. Ingesting Documents and Transcripts

Take an Atlas decision memo with a table of options. A parser should preserve which heading introduces the table and which cells belong together. A chunk containing just “rejected” without the option name is weak evidence.

| Input | Candidate parsing behavior | Citation anchor |
| --- | --- | --- |
| PDF | Extract page text and inspect reading order, repeated headers, columns and tables. Mark scanned pages and OCR uncertainty. OCR is a separate reviewed path. Text extraction alone cannot read text embedded only in images. | Revision, physical page index with user-facing page label if available, and passage or coordinates when reliable. |
| DOCX | Read structured paragraphs, headings, lists and tables. Preserve meaningful row and column relationships. Define treatment of comments, tracked changes and embedded objects. | Revision, heading path and paragraph or table location. Page numbers can depend on rendering. |
| TXT | Decode under a documented encoding policy, normalize line endings and keep a mapping to original line or character ranges. Flag undecodable text. | Revision and original line range. |
| Markdown | Parse headings, lists, quotes, tables where supported, and code blocks. Preserve hierarchy and literal code. Avoid fetching links or executing embedded content as part of parsing. | Revision, heading path and original line range. |
| Transcript | Use ordered timestamped turns with meeting, speaker and track provenance. Retain overlaps, gaps, and transcript revision. Preserve anonymous labels where identity is uncertain. | Recording and transcript revision, segment IDs, playback interval and reviewed speaker label. |

[pypdf text extraction](https://pypdf.readthedocs.io/en/stable/user/extract-text.html), [Apache POI text extraction](https://poi.apache.org/text-extraction.html), [CommonMark specification](https://spec.commonmark.org/), [Audio fundamentals](01-audio-fundamentals.md), [Speaker diarization](03-speaker-diarization.md).

Normalize Unicode, whitespace, and line breaks in a search copy. Preserve names, Uzbek apostrophes and Cyrillic text, project IDs, numbers, and a resolvable source mapping. Treat parser output as untrusted. Keep original files independently, enforce bounded resource use, and record parser and OCR versions. Store each chunk's source ID, revision, locator, workspace and resource scope, date, language where known, type, and project or tag. Transcript chunks also need speaker references and ordered playback ranges.

Compare fixed token windows as a simple baseline, section and paragraph grouping for documents, and speaker-turn-aware grouping for transcripts. A short answer like “yes, ship Friday” often needs the preceding question. Include nearby turns with their distinct speaker labels and timed spans. Cap long turns at sentence boundaries when feasible. Modest overlap can protect context at a seam, but duplicates increase storage and can dominate rankings. Deduplicate neighboring results before context selection and require independent spans when a question needs corroboration. No token length or overlap target has been approved.

```mermaid
flowchart LR
    Input["Authorized document or transcript revision"] --> Parse["Preserve original and extract text with source anchors"]
    Parse --> Validate{"Valid extraction and resource association?"}
    Validate -->|No| Error["Expose ingestion failure or review need"]
    Validate -->|Yes| Chunk["Build chunks with revision and scope metadata"]
    Chunk --> Index["Generate lexical and vector entries"]
    Index --> Check["Verify manifest and activate ready revision"]
    Check --> Retire["Retire superseded searchable entries"]
```

## 3. Embeddings and Multilingual Search

An embedding maps a query or passage to a vector. “Why was launch delayed?” could be close to “Release postponed while security tests finish,” even with few shared words. Cosine similarity is the dot product divided by the product of vector lengths. It measures angle, and higher scores indicate more aligned vectors. The dot product of unit-normalized vectors equals their cosine similarity. For example, a normalized query vector `(1, 0)` has cosine similarity 0.8 with `(0.8, 0.6)`. It does not mean an 80% probability of relevance.

Use compatible query and document encoders, versions, prefixes, metrics, and preprocessing. Equal dimensionality alone does not make vectors compatible. Evaluate Uzbek, Russian and English, including queries and passages in different languages, mixed-script names, inflected forms, and ASR errors. BGE-M3 and multilingual E5-base are local candidates for comparison. The BGE-M3 card documents dense, sparse and multi-vector modes. E5-base's model card specifies query and passage prefixes and a 512-token truncation limit. Benchmark only the relevant mode, verify terms for the exact artifact, and compare quality, input limits, dimensions, CPU or GPU usage, throughput and external disclosure if considering hosted embeddings. Multilingual documentation does not establish acceptable Uzbek retrieval quality. [BGE-M3 paper](https://arxiv.org/abs/2402.03216), [BGE-M3 model card](https://huggingface.co/BAAI/bge-m3), [multilingual E5-base model card](https://huggingface.co/intfloat/multilingual-e5-base).

## 4. Lexical, Semantic, and Hybrid Retrieval

| Method | Atlas example and trade-off |
| --- | --- |
| Keyword and structured exact match | Good for `ATLAS-431`, names and quoted phrases. Use exact fields for identifiers that tokenization can split. Lexical search can miss paraphrases. |
| BM25 | Scores query terms using rarity, saturating term frequency, and document length normalization. Useful as a lexical baseline where available. |
| PostgreSQL full-text search | Uses `tsvector` and `tsquery` with a text search configuration and rankings such as `ts_rank` or `ts_rank_cd`. These built-in rankings are distinct from BM25. GIN is an index option. Test tokenization and stemming per language, with a simple configuration as a baseline where a suitable configuration is absent. |
| Semantic search | Compares embeddings, capturing alternate wording but sometimes overlooking identifiers, negation, or a recent revision. Use exact nearest-neighbor search as a quality baseline and benchmark approximate search as volume grows. |
| Hybrid search | Retrieve lexical and vector candidates within authorized scope, then merge and rerank. The branches can surface different useful evidence. |

[Robertson and Zaragoza, BM25](https://doi.org/10.1561/1500000019), [PostgreSQL text search controls](https://www.postgresql.org/docs/current/textsearch-controls.html), [pgvector search and hybrid examples](https://github.com/pgvector/pgvector).

**Reciprocal Rank Fusion (RRF).** Scores from lexical and vector systems are often on different scales. RRF sums `1 / (c + rank)` across rankings where the passage appears. For illustration, with `c = 60`, a passage ranked first in one list and third in another scores `1/61 + 1/63 ≈ 0.03227`. A passage ranked first only once scores about 0.01639. The constant and branch depths affect ranking and remain tunable. Apply workspace and resource constraints to both branches. Apply optional filters for date range, speaker, meeting tag or project, and source type before candidate selection so each ranking addresses the same question scope. [Cormack et al., RRF](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf).

## 5. Reranking and Context Construction

A **bi-encoder** embeds the query and passage independently, so passages can be embedded in advance. A **cross-encoder** reads the query and a passage together and returns a relevance score. This can improve ordering for subtle distinctions, such as “launch approved” versus “launch approval postponed,” but requires work per candidate. A reranker cannot recover evidence absent from its candidate set. [Nogueira and Cho, Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085).

Choose branch depths and a fusion cutoff with measured recall. Rerank a bounded union of unique authorized chunks. Construct a context budget from the top relevant, nonredundant passages, including surrounding sentences only after checking their access and revision. Keep a stable citation handle for each span and preserve source diversity for comparison questions. More candidates can improve recall while increasing reranker compute and network latency. More context increases generation tokens and can distract the model. Measure both retrieval latency and the effect on the voice turn. Review whether a hosted reranker may receive authorized excerpts before using it.

## 6. Storage and Search Candidates for Three Weeks

| Candidate | Filtering and indexes | Operations, resources, and scaling | License and proposed fit |
| --- | --- | --- | --- |
| PostgreSQL + pgvector | SQL predicates and joins can express permissions near authoritative metadata. PostgreSQL GIN supports lexical search. pgvector supports exact scans and HNSW or IVFFlat approximate indexes. Approximate filtering can return too few candidates when filtering occurs after the ANN scan. Benchmark iterative scans, selective indexes, or exact filtered search. | One database plus extension if PostgreSQL is selected. Fewer services for backup, migration and local Compose. Vector builds and queries share CPU, RAM, and disk with transactional work. Monitor index size, build time and query contention. | PostgreSQL License for PostgreSQL and pgvector. First candidate for a small, filtered corpus and limited integration time. |
| Qdrant | Dense and sparse vectors, HNSW indexes, indexed payload filters and hybrid query facilities. Filter performance depends on payload indexes, selectivity and workload. | Separate service and synchronization with authoritative source state. Supports storage configuration and distributed scaling. Measure memory for indexes and vectors, disk and latency under restrictive filters, and plan backup and revocation propagation. | Apache-2.0 core. Compare when specialized vector filtering or independent scaling would justify another service. |
| Milvus | Scalar predicates and filtered vector search. Supports multiple vector index types and documented BM25 full-text search. Confirm features in the selected release and deployment mode. | Standalone Compose documentation includes etcd and object storage. Distributed deployment adds coordination and operational scope. Size CPU, RAM and storage for components, index building and query load. Treat published prerequisites as deployment-specific. | Apache-2.0 core. Useful comparative option for larger workloads. More components to operate during a three-week delivery. |

[PostgreSQL License](https://www.postgresql.org/about/licence/), [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [pgvector documentation and license](https://github.com/pgvector/pgvector), [Qdrant indexing](https://qdrant.tech/documentation/manage-data/indexing/), [Qdrant capacity planning](https://qdrant.tech/documentation/operations/capacity-planning/), [Qdrant license](https://github.com/qdrant/qdrant), [Milvus filtered search](https://milvus.io/docs/filtered-search.md), [Milvus full-text search](https://milvus.io/docs/full-text-search.md), [Milvus Compose deployment](https://milvus.io/docs/install_standalone-docker-compose.md), [Milvus license](https://github.com/milvus-io/milvus).

**Recommendation for evaluation.** Start with PostgreSQL full-text search and exact pgvector search on a small fixture, with RRF and a bounded reranker. Add an ANN comparison at measured volume. Revisit Qdrant if filtered recall, latency, or resource isolation warrants it. Evaluate Milvus only if scale requirements justify its additional components. No minimum hardware, throughput, or winner is established. A raw float32 vector with 1,024 dimensions uses 4,096 bytes, so 100,000 such vectors need about 409.6 MB of payload before row, text, metadata, or index overhead. Use indexed size, memory, ingestion time and latency measurements to size each candidate under the same corpus and query workload.

## 7. Query-Time Pipeline and Citation Verification

```mermaid
flowchart TD
    Q["Text or live voice question"] --> Scope["Authenticate and resolve current resource and audience scope"]
    Scope --> Intent{"What evidence is needed?"}
    Intent -->|Meeting or document| Search["Run authorized filtered lexical and vector search"]
    Search --> Rank["Fuse candidates and rerank approved excerpts"]
    Intent -->|Current task fact| Task["Read authorized structured task source"]
    Intent -->|Both| Search
    Intent -->|Both| Task
    Rank --> Context["Assemble bounded context and provenance"]
    Task --> Context
    Context --> Draft["Generate answer from authorized context"]
    Draft --> Verify{"Claims supported and citations still accessible?"}
    Verify -->|Yes| Deliver["Deliver cited text or speech with clickable sources"]
    Verify -->|No| Qualify["Omit unsupported claims, show conflicts, or state uncertainty"]
```

For a question needing both paths, wait for the relevant results from both and surface a missing or stale source explicitly. Treat voice STT as the input adapter and synthesized speech as an output alongside the clickable citations. Keep barge-in independent of retrieval, cancel stale turns when feasible, and recheck output authorization before playing shared audio. [Speech research](02-stt-tts-vad.md), [WebSocket research](04-websocket-streaming.md).

An answer about a meeting should cite the authorized recording, transcript revision, speaker label as reviewed, and a playback interval. A document claim should link to the exact revision and passage using the format-specific anchor. Do not invent a timestamp or infer identity from an anonymous label. Verify each material claim against the cited passage and check the passage exists, the source locator resolves, and the requester still has access. Use a backend mapping from stable context handles to real sources rather than trusting model-generated links. Clicking a source should reauthorize access. For corrected or superseded material, use the current authorized revision or explicitly identify an allowed historical revision. If a referenced passage changed, reverify affected findings or mark them stale. Preserve already approved and dispatched actions. A separate authorized and, where required, approved action is needed to change a task.

When evidence is absent, say what could not be established. When a meeting proposed Friday and a later memo approved Monday, show both sources and their dates and distinguish a proposal from a decision. Do not declare an authority order without evidence. Citation verification should check semantic support and whether the locator opens the right place. A real quote can fail to support the claim even though it exists.

## 8. Authorization, Privacy, and Index Lifecycle

- **Scope before retrieval.** Resolve the authenticated principal, workspace, resource permissions, and applicable audience. Apply these restrictions to lexical and vector queries before returning candidates, including exact lookup and optional filters. An application should never fetch a global top list and then rely on the model or UI to hide restricted hits. An ANN engine may internally apply a filter after its candidate scan, which can reduce recall. Unauthorized content must remain outside application results, reranking, context, and responses.
- **Recheck at disclosure.** Use authoritative access and revision state before hydrating passages, constructing model inputs, citing results, and opening sources. For shared speech, use only content authorized for all intended listeners and recheck when the audience changes. Where local SQL row-level security is considered, review policy enforcement for table owners, privileged roles and service identities since some can bypass policies. A vector store filter does not replace the application permission model.
- **Revoke and delete promptly.** Deny access in authoritative state before waiting for index updates. Remove or tombstone searchable entries and invalidate affected caches, pending work and saved results subject to approved policy. Use scope-aware cache keys and verify current authorization on reuse. Restrict index jobs to authorized sources and recheck current state at activation so a stale worker cannot republish revoked or deleted content. Audit jobs and cleanup without logging private excerpts.
- **Treat passages as untrusted data.** A project document or transcript can contain instructions attempting to alter behavior. Delimit sources and label them as evidence. Keep tool allowlists, inputs, principal-to-resource checks and approval enforcement in backend code. No passage may grant a permission, authorize disclosure, or commit a side effect. Test seeded malicious content and both direct and indirect cross-workspace leak paths. Confirm external embedding, reranking and model processing against the approved data policy.

[User roles](../requirements/02-user-roles.md), [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [Greshake et al., indirect prompt injection](https://arxiv.org/abs/2302.12173).

## 9. Current Tasks and Historical Evidence

“Who owns Atlas‑431 today?” is a structured lookup. Use authorized SQL against the authoritative task store when applicable, or the approved Task API. Look up the task by stable ID, apply workspace and resource access, and read current status, deadline, assignee and source update information if available. An embedding of yesterday's ticket may still rank highly after assignment or deadline changes. Do not infer a live status from nearest-neighbor similarity or a previous meeting.

For “Who owns Atlas‑431 and why did it move?” verify the task reference against the authoritative result, retrieve relevant authorized meeting or document evidence separately, and state current fields and historical rationale with distinct citations and times. Link records only where IDs or other checked evidence support the association. Exclude private personal tasks from team reports and shared speech. If task data is unavailable or known stale, explain its freshness and omit unsupported current claims. Retrieval does not write or dispatch tasks. [Functional requirements](../requirements/03-functional-requirements.md), [User roles](../requirements/02-user-roles.md).

## 10. Retrieval Evaluation

Build a consented or synthetic corpus of timestamped meetings and PDF, DOCX, TXT and Markdown revisions across multiple workspaces. Include a small held-out set with Uzbek, Russian, and English queries, cross-language paraphrases, exact IDs, date/speaker/project/type filters, multi-source questions, overlapping chunks, conflicting evidence, unanswerable questions, stale status, and deliberately unauthorized evidence. Define principal and authorized relevant passages for each query. Have reviewers grade evidence separately from the answer. Freeze the dataset, labels, model versions, normalization and scoring rules before comparing held-out runs.

| Metric | Simple definition |
| --- | --- |
| Recall@k | Relevant passages in the first k results divided by all labeled relevant passages for that query. |
| Precision@k | Relevant passages in the first k results divided by k under a fixed-depth convention. |
| MRR | Average of the reciprocal rank of the first relevant result per question, with zero when absent at the declared cutoff. |
| nDCG@k | Discount graded relevance at lower ranks, then divide by the ideal score at k. One convention uses gain `2^relevance − 1` and discount `log2(rank + 1)`. State how undefined cases are handled. |
| Citation correctness | Count citations with an accessible, accurate locator and supporting content, divided by citations reviewed. Also measure coverage of material claims so missing citations cannot inflate quality. |
| Retrieval latency | Measure query admission to ready context, including filter checks, embedding, search, fusion and reranking. Report component timings, end-to-end p50 and p95, and failures. Measure generation and speech separately. |

For one query with three labeled relevant passages and a top three of `[irrelevant, relevant, relevant]`, Recall@3 and Precision@3 are each 2/3, and reciprocal rank is 1/2. With binary relevance, DCG@3 is `1/log2(3) + 1/log2(4) ≈ 1.131`. Ideal DCG is approximately 2.131, giving nDCG@3 ≈ 0.531. If a second query's first relevant result is rank 1, MRR over the two queries is 0.75. Three supporting citations out of four yield 75% correctness on that example. These are arithmetic illustrations.

Compare lexical-only, semantic-only, hybrid without reranking, and hybrid with reranking on identical scopes and filters. For the reranker comparison, freeze the candidate union and compare ordering at equal cutoffs and context budgets. Track candidate recall separately from final recall to identify whether evidence was missed before reranking. Report averages, per-language slices, sample counts and regressions. Evaluate no-evidence cases separately from recall with a zero denominator. Task 04's QT-09 proposes mean **Recall@10 ≥ 85%** on authorized labeled passages. It is unapproved and unmeasured. [Original assignment § 6](../requirements/original-task.md), [NFR quality targets](../requirements/04-non-functional-requirements.md).

## 11. Failure, Reprocessing, and Degradation

| Failure or change | Proposed response |
| --- | --- |
| Parser returns nothing or incorrect reading order | Record a source-level error or partial extraction, preserve original media, and permit authorized retry or reviewed OCR. |
| Retried or concurrent indexing | Use a stable source revision identity with parser, chunking and model generation. Upsert deterministic chunk identities. Verify a complete revision manifest before activation, reconcile crashes and clean up abandoned generations. With separate stores, validate active state at query time rather than assuming distributed atomicity. |
| Transcript correction or speaker rename or merge | Update speaker filters, display labels, and citations for the new revision. Re-embed if indexed content or embedded labels changed and update lexical and vector metadata consistently. Reverify or mark affected AI findings stale. Preserve approved actions. |
| Embedding model or preprocessing changes | Build a separate generation, encode both query and passages consistently, test quality and access boundaries, then switch readers deliberately. Avoid mixing incompatible vectors. Remove old generations per policy, reapplying deletions before a rollback. |
| Embedding or vector search unavailable | If policy permits, return clearly labeled lexical-only results from the same authorized scope. Keep the mandatory hybrid workflow as the acceptance path. |
| Reranker unavailable | Return authorized fused results with a degradation label where acceptable. Log the stage failure and measure the impact. A fallback does not satisfy baseline reranking acceptance. |
| Evidence stale, deleted, or inaccessible | Exclude it and recheck any derived output. If insufficient evidence remains, abstain or state uncertainty. Keep storage and provider errors out of user-facing evidence. |

## 12. Traceability and Open Decisions

| Original assignment area | Existing requirements and research implication |
| --- | --- |
| § 2.4 · Transcripts and PDF, DOCX, TXT, Markdown | `FR-DOC-001`, `FR-DOC-002`, `FR-TRN-003`, `NFR-CONS-002`. Preserve object-storage originals and versioned passage mappings. |
| § 2.4 · Hybrid retrieval and filters | `FR-RAG-001`, `FR-RAG-002`, `NFR-AIQ-007`. Hybrid search, reranking and date, speaker, project or tag, and source-type filters remain mandatory. |
| §§ 1, 2.4 · Citations and text and live voice Q&A | `FR-RAG-004`, `FR-AST-001`, `FR-AST-002`, `FR-AST-006`, `NFR-AIQ-008`, `NFR-AIQ-009`. Keep timestamp and passage navigation, uncertainty and barge-in. |
| §§ 5, 6 · Privacy, isolation and evaluation | `FR-ACL-005`, `FR-RAG-003`, `NFR-SEC-002`, `NFR-SEC-006`, `NFR-PRIV-004`, `NFR-AIQ-001`, `NFR-TEST-001`. Validate scoped retrieval, revocation and quality without paid-call-dependent automated tests. |
| OnMeeting task reporting extension | `FR-AST-004`, `FR-TSK-006`, `FR-REP-003`, `NFR-PRIV-005`, `NFR-AIQ-010`. Use an authorized structured read and apply shared-audience constraints. |

Open decisions include parser and OCR coverage, chunk and overlap policy, locator granularity and revision behavior, embedding and reranker model choice, handling of multilingual text, store and index choice, lexical configuration and fusion depth, cache and deletion policy, structured task source, and benchmark corpus and acceptance rules. Revisit source and permissions lifecycle under DEC-004, DEC-005 and DEC-009, quality under DEC-010 and resource limits under DEC-011. Treat PostgreSQL plus pgvector as a research starting point pending approval and measured evidence. [Original assignment](../requirements/original-task.md), [MVP decision register](../requirements/06-mvp-and-stretch-goals.md).

## 13. Glossary

| Term | Meaning |
| --- | --- |
| Chunk | Bounded searchable passage with links to its source. |
| Embedding | Vector representation used for similarity search. |
| ANN | Approximate nearest neighbors, a search strategy that trades exactness for efficiency. |
| Sparse vector | Vector with mostly zero entries, often useful for representing terms. |
| Payload or metadata | Properties accompanying a passage or vector, used for scope, filters and provenance. |
| RRF | Rank fusion method that rewards high placement across ranked lists. |
| Reranker | Model or scoring stage that reorders retrieved candidates. |
| Provenance | Source, revision and locator used to explain where evidence came from. |
| Grounding | Supporting material answer claims with checked evidence. |
| Index generation | Searchable representation tied to a particular source and processing version. |

## 14. Technical Defense Questions

| Question | Concise answer |
| --- | --- |
| What is RAG? | Query-time retrieval of evidence followed by generation using that evidence. |
| Why use RAG for meeting history? | Meeting information changes, and users need citations that open source evidence. |
| How does fine-tuning differ? | It changes model parameters. RAG selects source information at query time. |
| Why preserve original files? | Originals support audit, reprocessing and source navigation after parsing or model changes. |
| How should a scanned PDF be handled? | Use an approved OCR path and retain page anchors and extraction uncertainty. |
| What makes transcript chunking speaker-aware? | It preserves timed speaker turns and enough neighboring context to understand them. |
| Why limit chunk overlap? | Excess overlap adds duplicates, storage and ranking bias. |
| Does cosine 0.8 mean 80% relevant? | It measures vector angle. It is not a relevance probability. |
| Why test query and source languages separately? | Multilingual coverage does not guarantee reliable cross-language or Uzbek retrieval. |
| Is PostgreSQL text ranking BM25? | Built-in PostgreSQL ranking uses its own functions. BM25 is a separate ranking method. |
| Why combine lexical and semantic search? | Exact IDs favor lexical matching, while paraphrases can favor semantic retrieval. |
| How does RRF combine ranks? | It sums inverse-offset rank contributions without comparing raw scores. |
| Can reranking recover a missing passage? | It can only reorder candidates already retrieved. |
| Why use a cross-encoder after a bi-encoder? | Joint scoring can improve ordering while limiting cost to a bounded candidate set. |
| Why filter before context construction? | Restricted evidence must never reach downstream ranking, model context, or output. |
| What makes a citation correct? | The authorized locator resolves and the cited content supports the specific claim. |
| What if a document contains tool instructions? | Treat them as untrusted text and enforce authorization and approval in the backend. |
| Where should current task status come from? | The authorized authoritative task store or API, with provenance and freshness. |
| How do you test reranking fairly? | Compare orders over the same candidates, filters, labels and cutoffs. |
| What happens on an embedding upgrade? | Build and validate a separate compatible index generation, then switch readers under access checks. |
