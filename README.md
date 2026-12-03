# CloudAdvisor AI

CloudAdvisor AI is a small Fundamentals of AI (CF321) academic project. It models a limited set of cloud application requirements in OWL 2 and uses the HermiT reasoner through Owlready2 to infer suitable AWS service recommendations.

Recommendations are simplified course policies. The app is an educational guide, not production architecture advice, and it does not connect to AWS or create cloud resources.

## Problem and intended users

The project helps CF321 students and early-stage application planners see how explicit application requirements can lead to ontology classifications and inferred service recommendations. It answers questions such as:

- Which services are inferred for a static, containerized, event-driven, or OS-control application?
- Which database service follows from a relational or key-value requirement?
- Which services follow from object storage, global delivery, or supported load-balancing requirements?
- How do the inferred services change when an input requirement changes?

The ontology contains fictional sample applications for repeatable reasoning and demonstrations.

## Main features

- A Streamlit single-page app accepts a project name, application type, database type, and three additional requirements.
- Each analysis uses a new isolated Owlready2 `World`, asserts only the selected requirement facts, and invokes HermiT with property-value inference enabled.
- The app displays actual inferred classifications and named `recommendedService` relationships, with supporting ontology axioms.
- It shows a dynamic conceptual overview grouped by the ontology's service categories and local AWS icons.
- It distinguishes asserted facts from inferred results and demonstrates fresh results after input changes.
- It has no authentication, database, external recommendation API, or real AWS operations.

## Supported service catalog

Amazon EC2; Amazon ECS with AWS Fargate; AWS Lambda; Amazon S3; Amazon RDS; Amazon DynamoDB; Amazon CloudFront; and Elastic Load Balancing.

## Ontology and reasoning

The authoritative knowledge model is [`ontology/cloudadvisor.owl`](ontology/cloudadvisor.owl). Its main classes include `Application`, `CloudService`, and `Requirement`; four workload types; four service categories; and nine requirement types. The model includes the object properties `hasRequirement` and `recommendedService`, relevant data properties, named service/requirement/sample individuals, equivalent class definitions, value restrictions, and disjointness axioms.

The recommendation workflow is:

1. The UI maps user selections to existing requirement individuals; it does not decide which services to recommend.
2. [`reasoning.py`](reasoning.py) loads the OWL file into a fresh world and creates an assessment individual.
3. The selected requirement facts are asserted and HermiT runs.
4. The app reads the new individual's inferred application classes and `recommendedService` links and renders only those service results.

The ontology follows the Open World Assumption: a missing fact is unknown, not false. Conflicting workload facts can make the ontology inconsistent. Several requirements can produce multiple services; duplicate service relations are returned once. See [`ontology/ontology-design.md`](ontology/ontology-design.md) and [`ontology/queries.md`](ontology/queries.md).

The architecture overview groups inferred services. Its connector indicates an assessment-to-recommendation relationship, not a reasoner-inferred network path. The explanation is presentation text supported by the ontology axioms, not a formal HermiT justification trace.

## Project files

- `ontology/cloudadvisor.owl` — one authoritative OWL knowledge model.
- `ontology/queries.md` — Manchester OWL Syntax DL Queries and recorded results.
- `tests/test_ontology.py` — ontology consistency, inference, input-change, open-world, and conflict tests.
- `tests/test_reasoning.py` — application reasoning, mapping, isolation, update, deduplication, and failure tests.
- `docs/academic-compliance.md` — CF321 requirement matrix.
- `docs/test-results.md` — expected/actual cases and verification provenance.
- `docs/demo-guide.md` — Protégé and Streamlit demonstration steps.
- `assets/icons/aws/` — local official AWS service SVGs and source attribution.
- `assets/branding/cloudadvisor-mark.svg` — original project branding mark.

## Setup on Windows

### Requirements

- Python 3.13 (the verified version).
- Java Development Kit 21.
- Protégé 5.6.9 for the ontology demonstration.
- Git for local repository work.

### Create a fresh virtual environment

Run these commands from the project root. They do not require PowerShell activation, which may be restricted by local policy:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe work\manual_install_owlready2.py
.\.venv\Scripts\python.exe -m pip install streamlit==1.68.0
.\.venv\Scripts\python.exe -m pip check
```

The project includes the Owlready2 0.51 source archive and a small manual installer. The installer copies the pure-Python package into the active interpreter's site-packages and omits the optional optimized Cython extension. Run it only in a fresh virtual environment; it refuses to overwrite an existing Owlready2 installation. This avoids requiring Microsoft C++ Build Tools. The pinned versions are recorded in `requirements.txt`; do not use a source build of Owlready2 when reproducing this compiler-free installation method.

Install JDK 21 separately using the vendor's standard installer. No system-wide PATH modification is required. Java resolution checks `CLOUDADVISOR_JAVA_EXE`, then `JAVA_HOME`, then the verified Windows JDK 21 default installation, and finally `java` on PATH. This prefers a direct JDK executable over Java shims on PATH. If Java is installed elsewhere, set the per-shell executable path, for example:

```powershell
if ($env:JAVA_HOME) { $env:CLOUDADVISOR_JAVA_EXE = Join-Path $env:JAVA_HOME 'bin\java.exe' }
```

HermiT temporary files are written under the project-local `work/tmp` directory automatically; no global temp or PATH change is needed. The project root, ontology, temp directory, and manual installer paths are resolved relative to the project files.

### Start the application

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL Streamlit prints, normally `http://localhost:8501`.

## Test and verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_reasoning.py" -v
.\.venv\Scripts\python.exe tests\test_ontology.py
.\.venv\Scripts\python.exe -m pip check
```

See [`docs/test-results.md`](docs/test-results.md) for representative expected and actual results and a separation of automated tests from owner-performed manual checks.

## Protégé demonstration

Open `ontology/cloudadvisor.owl` in Protégé, start HermiT, and enter the expressions in `ontology/queries.md` in the DL Query tab. The project owner reports manually checking ontology loading, hierarchy, logical axioms, HermiT reasoning, classification and service queries, fact modification, and restoration of the original ontology. The automated Python tests are separate evidence; see [`docs/demo-guide.md`](docs/demo-guide.md) for a repeatable demonstration procedure.

## AWS icon attribution

The eight local 64 px SVGs are unmodified assets from the official AWS Architecture Icon package, release `07312026`. AWS's icon page permits use of the assets in architecture diagrams. Package URL, original package filenames, and the ECS icon choice are documented in [`assets/icons/aws/SOURCES.md`](assets/icons/aws/SOURCES.md). The app embeds the local assets and makes no runtime icon requests.

## Creativity Bonus and limitations

The integrated Streamlit app visibly uses reasoner-derived results, an example of the optional integrated-application extension described in the assignment. This README does not claim that a Creativity Bonus has been awarded. The service policies and category diagram are educational simplifications; the app does not guarantee production security, availability, scalability, or architecture correctness.

