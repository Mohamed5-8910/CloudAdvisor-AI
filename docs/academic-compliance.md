# CF321 Academic Compliance

This matrix is based on the supplied `CF321_Project_2_Description.pdf`, the project files, actual automated HermiT tests, and owner-reported manual Protégé checks. Manual checks are attributed to the project owner and are not represented as independently executed Codex tests.

| Requirement | Implementation and evidence | Verification status |
|---|---|---|
| Define a problem, intended user, and questions | CloudAdvisor helps CF321 students and early-stage application planners explore service inferences from application needs; overview and questions are in `README.md`. | Present in documentation |
| Build an OWL ontology in Protégé with classes, subclasses, object/data properties, individuals, definitions and restrictions | `ontology/cloudadvisor.owl`; design summary in `ontology/ontology-design.md`; sample app, requirement, and service individuals. | File inspected; owner reports Protégé opened and inspected the model |
| Use a compatible reasoner; check consistency and derive conclusions | Owlready2 0.51 calls HermiT with property-value inference; the Python suite checks consistency, inferred types, and named service links. | Automated tests pass; owner reports HermiT run in Protégé |
| Demonstrate facts, applicable axioms, and inferred results | `docs/test-results.md`, `ontology/queries.md`, and the app's staged reasoning explanation. | Automated results recorded; owner reports manual Protégé query demonstration |
| State the queries used and what they answer | Prefixed Manchester DL Queries and expected/automated actual individuals in `ontology/queries.md`. | Syntax reviewed against ontology IRI and entity names; owner reports manual query checks |
| Test representative cases with expected/actual and changed-input inference | `tests/test_ontology.py`, `tests/test_reasoning.py`, and `docs/test-results.md`. | 16 automated tests rerun and pass; owner also reports manual input-change/restoration demo |
| Include OWL, sample data, queries, README, setup, reasoner instructions, and integrated app source | `ontology/cloudadvisor.owl`, README, docs, `app.py`, `reasoning.py`, and tests. Sample data is part of the authoritative ontology. | Present |
| Optional integrated application / Creativity Bonus | Streamlit visibly displays actual HermiT-derived recommendations and changes them after new inputs. The project owner decides bonus eligibility; no award is claimed here. | Integrated behavior verified; bonus award not asserted |
| Team/idea registration | The PDF directs the team leader to submit the registration form. No registration receipt or submission record is present in the project files. | Owner confirmation required; not verifiable from this repository |

The project does not use SWRL, search, or machine learning. These are not required for the selected OWL reasoning approach. LinkedIn posting and the example idea topics are optional in the description.
