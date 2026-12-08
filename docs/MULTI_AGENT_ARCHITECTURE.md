# AI University Match for Students — Multi-Agent Architecture

**Senior Seminar I | Technical documentation | December 2026**

## 1. Design objective

AI University Match is a hybrid, evidence-grounded recommendation system for Nigerian students using WAEC results to explore undergraduate programs in the United States. Its goal is to produce useful, personalized and explainable recommendations without inventing admission requirements, credential equivalencies, tuition or scholarship eligibility.

The architecture divides the problem into specialized stages. LLMs handle tasks that benefit from natural-language interpretation, while deterministic components handle grade comparisons, eligibility-status aggregation, preferences and financial calculations. A stage called an agent is not necessarily an autonomous LLM. The system does not rely on unstructured agent-to-agent conversations: stages exchange structured Python objects, dictionaries and validated Pydantic responses.

## 2. System architecture

```mermaid
flowchart TD
    A[React frontend] --> B[FastAPI backend]
    B --> C[Recommendation service]
    C --> D[PostgreSQL retrieval]
    D --> E[Database recommendation workflow]
    C --> F[Dynamic discovery when needed]
    F --> G[Official source research and extraction]
    G --> H[Academic, fit and financial matching]
    E --> I[Combine and rank]
    H --> I
    I --> J[Structured response with sources]
```

The React/TypeScript frontend collects academic results and preferences and displays structured recommendations. FastAPI provides the application API. PostgreSQL stores students, credentials, universities, programs, admission requirements, source records and financial records. SQLAlchemy handles database access; Pydantic validates response structures.

The recommendation service loads the student's WAEC results, normalizes subject names and excludes conflicting grade entries rather than choosing one without evidence. An explicit intended-major override is reflected in the preference snapshot. It queries US programs corresponding to the requested majors.

The application has two coordinated recommendation paths:

- **Database-backed recommendations:** evaluate already recorded, sourced admission requirements, then enrich the result via the multi-agent workflow.
- **Dynamic discovery:** when fewer than three database programs are available for a requested major and AI is enabled, search for additional institutions. The supplied current service requests up to one additional university in the discovery call; this differs from the isolated discovery evaluation, which requests three per major. Discovery failure does not discard existing database recommendations.

## 3. Agent responsibilities and outputs

| Stage | Main input | Operation | Output | Verification/control |
|---|---|---|---|---|
| University discovery | Intended majors, regions, web-source excerpts | LLM generates potential university-program pairs | Structured candidates with names, source URLs, domains and evidence | Pydantic schema, source URL/domain membership, supported name, copied evidence, degree and major markers, deduplication |
| University research | Accepted candidate and official domain, student country, credential, academic year | Retrieve official admission, location, tuition and scholarship sources | Categorized source collection | Institutional-domain constraints, retrieval metadata |
| Information extraction | Source collection | LLM extracts structured facts and supporting excerpts | Structured location, admission, tuition, scholarship data | Schema validation, evidence checked against retrieved material |
| Academic matching | WAEC grades and sourced requirements | Deterministic grade and criterion evaluation | SATISFIED, NOT_SATISFIED or UNKNOWN with reasons and sources | Credential applicability; no unsupported grade conversion; insufficient data produces UNKNOWN |
| University fit | University/program metadata and student preferences | Deterministic comparison of majors and geographic preferences | Match indicators, fit score and explanation | Evaluate known preferences; missing information is not a confirmed match |
| Financial aid | Tuition/scholarship evidence, budget and preferences | Deterministic budget comparison and opportunity assessment | Tuition, affordability status, funding gap, scholarship information and provenance | Appropriate academic year and tuition scope; no assumed scholarship award |

A degree's existence is not the same as a student's eligibility. Each stage is responsible for its own output and cannot substitute a plausible claim for unsupported evidence.

## 4. How agents communicate

### Database-backed workflow

```mermaid
flowchart TD
    A[Student country, grades and preferences] --> B[Retrieve sourced requirements]
    B --> C[Evaluate subject and aggregate criteria]
    C --> D[Recommendation object]
    D --> E[LangGraph multi-agent workflow]
    E --> F[Academic, fit and financial fields]
    F --> G[Rank and return]
```

The service calls `evaluate_program` with the student, university, program and normalized student results. It retrieves admission requirements through `get_verified_requirements` and attaches the source records to assessment objects. Required assessments are combined using the following precedence: any demonstrably failed mandatory criterion produces NOT_SATISFIED; otherwise, missing or insufficient evidence produces UNKNOWN; SATISFIED requires all evaluated mandatory criteria to be satisfied. If no required criteria are available, the evaluated status is UNKNOWN.

The resulting `ProgramRecommendationResponse` is passed to `run_multi_agent_workflow` with:

- University and program objects
- Student country and formatted academic results
- Student preferences (major, geography, tuition budget, scholarship preferences)
- The recommendation object containing evidence and statuses
- `use_ai=False` in the current database-backed service call

LangGraph coordinates academic matching, university fit and financial aid stages. The stages enrich the recommendation with their respective outputs; the service subsequently reads the completed response. Prior database response traces expose `executed_agents` as `academic_matching`, `university_fit`, and `financial_aid`. The current graph source confirms that the state is typed as `MultiAgentState`. The entry point constructs an initial state with eight keys: `university`, `program`, `student_country`, `academic_results`, `preferences`, `recommendation`, `use_ai`, and `executed_agents` (initially empty). It invokes the compiled graph and returns `result["recommendation"]`. The declared graph uses fixed directed edges, not conditional routing:

```mermaid
flowchart TD
    A[START] --> B[academic_agent]
    B --> C[university_fit_agent]
    C --> D[financial_aid_agent]
    D --> E[finalize]
    E --> F[END]
```

`build_multi_agent_graph()` creates `StateGraph(MultiAgentState)`, registers the three specialized agents and the finalization node, adds the edges and compiles the graph. This is a sequential, state-mediated workflow; the agents do not exchange free-form messages. The live traces for all 18 recommendations record the same three agent stages in order. The finalization node is registered as `finalize` and invokes `finalize_recommendation`; it is not separately listed in the returned executed-agent trace. The node implementations and full type declaration were not supplied, so this documents the initial state and graph structure without assuming undocumented internal state updates.

**Important distinction:** the current database-backed production path intentionally disables AI calls in this graph invocation. The graph is an orchestration mechanism, not evidence that an LLM generated every recommendation.

### Dynamic discovery workflow

```mermaid
flowchart TD
    A[Requested major and regions] --> B[Search university sources]
    B --> C[Generate candidate JSON]
    C --> D{Evidence checks pass?}
    D -- Yes --> E[Accepted candidates]
    D -- No --> F[Reject and optionally recover]
    F --> C
    E --> G[Official university research]
    G --> H[Structured information extraction]
    H --> I[Academic, fit and financial evaluation]
    I --> J[Source-backed recommendation]
```

The discovery stage returns a validated `DiscoveredUniversity` object containing `university_name`, `program_name`, `country`, `state`, `official_domain`, `program_source_url`, `evidence_text`, `matched_major`, and retrieval metadata. University research uses these identifiers to collect information specific to the institution and degree. The extraction stage processes that material into typed facts and evidence links. Downstream services consume those facts without assuming the AI's claims are correct merely because the response parses.

The discovery path is orchestrated through service functions, not one six-node LangGraph. Discovery generation receives retrieved source excerpts and a restricted JSON schema. The validator rejects unsupported candidates and may supply feedback to a recovery generation. Region preferences are not strict exclusions; a nationwide fallback may be used. Successful results can be cached.

## 5. Generate–Verify–Revise (GVR)

The GVR workflow investigates whether a grounded LLM assessment becomes more reliable when it is checked against a deterministic academic matcher. This is distinct from the database-backed multi-agent recommendation graph.

```mermaid
flowchart TD
    A[Student grades and official criteria] --> B[Generate grounded assessment]
    A --> C[Deterministic matcher]
    B --> D[Verify explicit status]
    C --> D
    D --> E{Status consistent?}
    E -- Yes --> F[Return verified response]
    E -- No --> G{Revision budget left?}
    G -- Yes --> H[Revise using feedback and evidence]
    H --> D
    G -- No --> I[Return unverified response and issues]
```

1. **Generate:** provide the model with student results, program, verified requirement excerpts and a required response format. The model must distinguish insufficient evidence from failure, and must not invent a credential equivalence.
2. **Verify:** extract the explicit evaluation status and compare it with the deterministic matcher's status. A missing/malformed status or mismatch yields an issue.
3. **Revise:** pass the previous response, verification issues, original evidence and expected matcher status back to the model. Require a corrected supported assessment.
4. **Terminate:** accept a consistent result or stop after two revisions, returning outstanding issues if verification still fails.

The supplied `generate_verify_revise` implementation returns a `RevisionLoopResult` with `initial_response`, `final_response`, `verified`, `revisions` and `issues`. The comparative experiment imports this function from `app/ai/revision_loop.py` and starts with the paired source-grounded response, rather than generating an unrelated second initial response. Prior project work also implemented and tested LangGraph routing for GVR; the December comparison specifically invokes the procedural helper. Do not describe the benchmark as executing the LangGraph graph unless its actual runner is changed to do so.

The verification target is a matcher prediction, not the manually assigned gold label. Gold labels are held separately for evaluation. Passing verification establishes status consistency under the implemented rules; it does not establish that every sentence is factually correct or that the matcher itself is correct.

### Worked example

Student: Nigerian WAEC applicant with Mathematics A1. Program: University of Illinois Urbana-Champaign, Computer Science. Recorded criterion: mathematics coursework of at least 3.5 years and trigonometry or higher.

- The grade establishes a recorded WAEC Mathematics result but not duration or US course level.
- Deterministic result: UNKNOWN.
- Illustrative unsupported LLM result: SATISFIED because A1 supposedly proves the 3.5-year requirement.
- Verification rejects the status mismatch.
- Revision feedback instructs the model to retain only supported claims and explain why the available grade is insufficient.

The resulting assessment should distinguish a strong grade from proof of coursework equivalence. Even satisfaction of an isolated criterion would not guarantee admission.

## 6. Ranking and output

The service merges database and discovered recommendations. Its current ranking keys, in priority order, are:

1. Evaluated requirements status: SATISFIED, UNKNOWN, NOT_SATISFIED.
2. Presence of recorded subject/aggregate assessments.
3. Affordability: within budget, unknown, above budget.
4. Region match: true, unknown, false.
5. University name as a deterministic tie-breaker.

It exposes both `evaluated_requirements_status` and `academic_status`. The former concerns recorded mandatory requirements. The latter remains UNKNOWN when complete requirement coverage is not established, except that the current implementation may report NOT_SATISFIED when a required criterion is demonstrably unmet. `requirements_complete` is false in this situation. These fields are not an admission decision.

The output includes reasons, source records, financial information, fit results, origin (database or discovery), and where available execution and AI-verification metadata. A missing financial source does not become a zero tuition amount. Scholarship opportunities are not guaranteed awards.

## 7. Evaluation evidence and limitations

The criterion-level comparison used six synthetic WAEC profiles and five universities, yielding 30 cases evaluated by four methods:

| Method | Correct | Accuracy |
|---|---:|---:|
| Direct LLM baseline | 23/30 | 76.7% |
| Source-grounded LLM | 26/30 | 86.7% |
| Generate–Verify–Revise | 29/30 | 96.7% |
| Deterministic matcher | 29/30 | 96.7% |

The comparison used Groq with `qwen/qwen3.8-27b`. A conservative single-reviewer explanation audit flagged unsupported/incorrect claims in 13/30 baseline, 5/30 grounded and 3/30 GVR responses. The GVR result is 20 percentage points above the baseline, but the same criterion accuracy as the deterministic matcher. This is evidence for improved agreement on the bounded benchmark, not proof of general admission accuracy. The matcher did not distinguish a complete record with too few qualifying WKU credits from an incomplete record; GVR inherited this discrepancy.

The separate production discovery experiment returned 30 programs across 10 majors after retries. Final independent source review confirmed the existence and subject relevance of all 30 returned programs, with one related specialization and source/modality caveats. This does not establish individual eligibility or discovery recall.

The live database service integration completed six synthetic profile requests, returning three Computer Science programs for each (18 total), and financial payloads were present for all. Independent review of the returned records against the official UIUC, WVU and WKU requirements found 17/18 (94.4%) program-level academic statuses correct and 23/24 (95.8%) returned subject/aggregate assessment records correct. The 24 assessment records count UIUC's combined mathematics duration/course-level item as one. All 18 returned the expected major, preserved academic source links and reported the three agents in order. The one error was S03 at WKU: its complete synthetic record contains only two qualifying credits, but completeness was not conveyed to the matcher, so it returned UNKNOWN instead of NOT_SATISFIED. The same mismatch occurred in the controlled comparison. These are criterion-level and recorded-requirement integration results, not observed admission outcomes. The integration bypassed HTTP/frontend and injected synthetic grades into the live service; finance payload presence does not establish affordability accuracy. See live_recommendation_audit.csv and live_assessment_audit.csv for case-level evidence.

### Verification boundaries

- Exact excerpt matching supports traceability, not semantic truth.
- Pydantic validation checks structure, not factual accuracy.
- Status consistency is not comprehensive factual verification.
- Some sources lack the required credential, academic year, delivery mode or other important details.
- Rate limits may interrupt discovery or generation; bounded retries and graceful fallback protect availability.
- No component guarantees admission, scholarship funding or affordability.
- The benchmark is small, uses synthetic profiles and covers WAEC criteria only; broader evaluation is future work.

## 8. Code map

| File | Role |
|---|---|
| `app/services/recommendation_service.py` | Main orchestration, source-backed evaluation, ranking |
| `app/services/admission_retrieval.py` | Database requirement retrieval |
| `app/services/admission_matcher.py` | Subject-level WAEC rules |
| `app/services/aggregate_matcher.py` | Credits, GPA and percentage criteria |
| `app/ai/workflows/multi_agent_graph.py` | LangGraph coordination for database workflow |
| `app/ai/agents/university_discovery.py` | Candidate generation and validation |
| `app/services/university_research.py` | University information retrieval |
| `app/ai/agents/university_information.py` | Structured factual extraction |
| `app/services/discovery_recommendation_service.py` | Dynamic recommendation orchestration |
| `app/services/discovery_academic_matcher.py` | Discovered admission criterion evaluation |
| `app/ai/agents/university_fit.py` | Preference matching |
| `app/ai/agents/financial_aid.py` and `app/services/discovery_financial_matcher.py` | Financial assessment |
| `app/ai/verification.py` | Status extraction and consistency checks |
| `app/ai/revision_loop.py` | Bounded procedural GVR |
| `app/ai/client.py` and `app/ai/generation.py` | Provider configuration, generation and bounded retries |
| `app/experiments/evaluation/` | Comparative, discovery and recommendation evaluations |

**Documentation basis:** current supplied recommendation/discovery service source, GVR helper and comparison runner, previous architecture handoff, prior response traces and reported experiment logs. The supplied current multi_agent_graph.py confirms the named nodes, initial-state fields and sequential edges; full node implementations and state type declaration were not supplied. The diagrams describe observed orchestration and data flow rather than claiming all agents execute in one graph.
