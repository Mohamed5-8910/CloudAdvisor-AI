# CloudAdvisor AI Test Results

## Automated verification

Final acceptance verification ran the existing test modules in the project virtual environment, using the configured JDK 21 executable and the project-local `work/tmp` directory.

| Suite | Actual result | Status |
|---|---|---|
| `tests/test_ontology.py` | 8 tests ran; all passed. Covers ontology consistency/hierarchy, inferred workload classes and service links, databases and multi-requirement cases, incomplete information, duplicate S3 result, fresh reasoning after fact change, and conflict inconsistency. | Pass |
| `tests/test_reasoning.py` | 8 tests ran; all passed. Covers four application types, relational/key-value databases, multiple needs, duplicate prevention, changing inputs, isolated assessments, reasoner error handling, and invalid form input. | Pass |
| `python -m pip check` | No broken requirements found. | Pass |
| Streamlit page state (earlier UI verification session) | AppTest loaded the page without app exceptions; the initial state and a reasoner-derived assessment rendered. | Pass (earlier session; fresh final probe did not complete) |
| AWS local icon assets | Eight expected SVG files are present and parse as XML; the browser showed the local icons in rendered service cards and the category diagram. | Pass |

## Representative expected and actual results

These result sets match the HermiT output in `work/step02_reasoner_results.json` and the automated assertions in both test suites.

| Input facts | Expected result | Actual result | Status |
|---|---|---|---|
| Static website hosting + global content delivery | Amazon S3; Amazon CloudFront | Amazon S3; Amazon CloudFront | Pass (browser scenario) |
| Containerized workload + relational database + object storage + global delivery + load balancing | Amazon ECS with AWS Fargate; Amazon RDS; Amazon S3; Amazon CloudFront; Elastic Load Balancing | Same five services | Pass (automated and browser scenario) |
| Event-driven functions + key-value database + object storage + global delivery + load balancing | AWS Lambda; Amazon DynamoDB; Amazon S3; Amazon CloudFront; no load-balancer inference under the current policy | AWS Lambda; Amazon DynamoDB; Amazon S3; Amazon CloudFront; no Elastic Load Balancing | Pass (browser scenario) |
| Containerized prototype with only a containerized-workload fact | Amazon ECS with AWS Fargate; no database inference | Amazon ECS with AWS Fargate only | Pass |
| Application with no requirement facts in the sample data | No currently derivable recommendation | No currently derivable recommendation | Pass |
| Remove the event-function requirement and reason in a fresh world | Lambda inference disappears; DynamoDB and S3 remain from their independent facts | Lambda absent; DynamoDB and S3 remain | Pass |
| Assert conflicting containerized and OS-control workload facts | HermiT reports inconsistency | Expected `OwlReadyInconsistentOntologyError` raised | Pass |
| Static hosting and object-storage policies both support S3 | One S3 relationship, not duplicates | One Amazon S3 relationship | Pass |

The application test suite also checks that changing the workload and reanalyzing does not retain earlier recommendations from another fresh reasoning world. The browser scenario confirmed the old ECS, RDS, and Elastic Load Balancing cards disappear after the event-driven reanalysis.

## Final acceptance environment boundary

The local HermiT suites and `pip check` were rerun in this environment and passed. A fresh Streamlit process was invoked, but the sandbox denied binding its loopback socket (`127.0.0.1:8765`) with an access-permissions error, so HTTP startup was not independently confirmed during final acceptance. A new Streamlit AppTest probe also did not complete and was stopped; it is not counted as a passing check. The project owner reports that the application runs on their Windows computer, and the earlier UI verification session recorded the browser scenarios below. Run the documented startup command on the owner's computer for the final live demonstration.

## Browser/application verification

The local Streamlit page was interacted with in a browser during UI verification. The three scenarios above returned the expected services. The UI displayed the prior result as stale after input edits, disabled Analyze Project while reasoning ran, then replaced the old results after a successful fresh HermiT run. Screenshots were visually inspected during the session but were not saved as repository artifacts. Desktop layout was inspected; a separate narrow-device viewport was not recorded.

## Owner-performed Protégé checks

The project owner reports manually verifying Protégé loading, the class hierarchy, logical axioms, HermiT execution, classification and service recommendation queries, a modified input fact, and restoration of the authoritative ontology. These are owner-reported manual checks, not Codex-executed GUI test results. No screenshot/transcript evidence was provided in the project files.

## Integrity

The authoritative ontology SHA-256 before and after final verification is:

```text
783D0631304011A32070E7A344CCC07A4A2717D895AC66AE682CF02FD5082FA4
```

No ontology recommendation rules or application reasoning behavior were changed for delivery preparation.
