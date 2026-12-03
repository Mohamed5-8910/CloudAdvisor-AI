# CloudAdvisor AI ontology design

## Source of truth and scope

`cloudadvisor.owl` is the single authoritative knowledge model. Tests load this OWL file directly; they do not maintain a second Python copy of its classes, axioms, or service data. A separate `build_ontology.py` is intentionally omitted to avoid drift from edits made in Protégé.

The ontology represents a small academic policy model. It describes service options and infers named recommendations from application requirements. These policies are illustrative and are not production AWS architecture guidance.

## Classes

- **Core:** `Application`, `CloudService`, `Requirement`.
- **Application types:** `StaticWebsite`, `ContainerizedApplication`, `EventDrivenApplication`, `VirtualServerApplication`.
- **Service categories:** `ComputeService`, `StorageService`, `DatabaseService`, `NetworkingService`.
- **Requirement types:** `StaticWebsiteHostingRequirement`, `ContainerizedWorkloadRequirement`, `EventDrivenFunctionRequirement`, `OSControlRequirement`, `RelationalDatabaseRequirement`, `KeyValueDatabaseRequirement`, `ObjectStorageRequirement`, `GlobalContentDeliveryRequirement`, `LoadBalancingRequirement`.
- **Requirement-derived application classes:** `RelationalDatabaseApplication`, `KeyValueDatabaseApplication`, `ObjectStorageApplication`, `GlobalContentDeliveryApplication`, `LoadBalancedApplication`.

The four workload types are equivalent to `Application` plus the corresponding existential `hasRequirement` restriction. `LoadBalancedApplication` is equivalent to an application with a load-balancing requirement and either a containerized or virtual-server workload.

## Properties

| Property | Type | Domain | Range | Purpose |
|---|---|---|---|---|
| `hasRequirement` | Object | `Application` | `Requirement` | Records an explicitly known application need. |
| `recommendedService` | Object | `Application` | `CloudService` | Carries a named service link inferred by the reasoner. |
| `applicationName` | Data, functional | `Application` | string | Human-readable sample name. |
| `requirementDetail` | Data, functional | `Requirement` | string | Human-readable requirement description. |
| `serviceProvider` | Data, functional | `CloudService` | string | Provider label for the catalog. |

`Application` also has universal restrictions limiting `hasRequirement` to `Requirement` and `recommendedService` to `CloudService`.

## Service individuals and categories

| Individual (label) | Category |
|---|---|
| `AmazonS3` (Amazon S3) | Storage |
| `AmazonEC2` (Amazon EC2) | Compute |
| `AmazonECSWithAWSFargate` (Amazon ECS with AWS Fargate) | Compute |
| `AWSLambda` (AWS Lambda) | Compute |
| `AmazonRDS` (Amazon RDS) | Database |
| `AmazonDynamoDB` (Amazon DynamoDB) | Database |
| `AmazonCloudFront` (Amazon CloudFront) | Networking |
| `ElasticLoadBalancing` (Elastic Load Balancing) | Networking |

Service catalog individuals, requirement individuals, and sample applications are explicitly declared different. OWL does not otherwise assume that different names denote different individuals.

## Recommendation axioms

Each application type below is defined through its requirement facts. Its subclass axioms use `recommendedService value <named-service>`; HermiT is run with property-value inference enabled so those restrictions yield retrievable named object-property links.

| Inferred application condition | Inferred recommendation |
|---|---|
| `StaticWebsite` | `AmazonS3` |
| `ContainerizedApplication` | `AmazonECSWithAWSFargate` |
| `EventDrivenApplication` | `AWSLambda` |
| `VirtualServerApplication` | `AmazonEC2` |
| `RelationalDatabaseApplication` | `AmazonRDS` |
| `KeyValueDatabaseApplication` | `AmazonDynamoDB` |
| `ObjectStorageApplication` | `AmazonS3` |
| `GlobalContentDeliveryApplication` | `AmazonCloudFront` |
| `LoadBalancedApplication` | `ElasticLoadBalancing` |

`LoadBalancedApplication` only covers containerized and virtual-server workloads. Separate workload classes, service categories, and requirement types are disjoint where appropriate. A sample that asserts both containerized-workload and OS-control requirements is therefore classified into disjoint workload types and HermiT reports the ontology inconsistent.

## Sample applications

All six sample applications are asserted only as `Application`; their workload classes and recommendations are left for reasoning.

- `static_portfolio_website`: static hosting and object storage. Both policies yield S3; the resulting relationship is one unique OWL triple.
- `containerized_ecommerce_application`: container workload, relational database, object storage, global content delivery, and load balancing.
- `event_driven_application`: event-driven functions, key-value database, and object storage.
- `virtual_server_application`: OS control, relational database, load balancing, and object storage.
- `incomplete_container_prototype`: only a container-workload fact; ECS is inferred, but missing database requirements do not imply that no database is needed.
- `unspecified_application`: no recorded requirements and no currently derivable recommendation.

## Reasoning semantics and reruns

The ontology follows the Open World Assumption. Missing `hasRequirement` facts are unknown, not false. Empty inferred recommendations mean only that the current facts do not entail a recommendation.

Conflicting workload requirements can make an ontology inconsistent because the corresponding workload classes are disjoint. Multiple independent requirements may yield multiple services. Duplicate policies for S3 yield one relationship because the ontology graph stores a unique property assertion.

Owlready2 adds inferred object-property assertions to the active ontology. For changed inputs, load the asserted OWL file into a fresh `World`, apply the changed facts, and run HermiT again. This prevents results from a previous classification pass from being mistaken for current recommendations.

## Environment and reproducibility

The verified environment is the existing Python 3.13 `.venv`, Owlready2 0.51, Streamlit 1.68.0, and JDK 21. Owlready2's optimized Cython extension is optional. In this environment the 0.51 source release was manually installed into the venv's `site-packages` with that extension omitted. This follows Owlready2's documented manual-install option and avoids installing a C++ compiler.

Set the executable and temporary directory before reasoning:

```python
import os
import shutil
import tempfile
from pathlib import Path
import owlready2

project_root = Path(__file__).resolve().parent.parent
reasoner_tmp = project_root / "work" / "tmp"
reasoner_tmp.mkdir(parents=True, exist_ok=True)
tempfile.tempdir = str(reasoner_tmp)
java_exe = os.environ.get("CLOUDADVISOR_JAVA_EXE")
if not java_exe and os.environ.get("JAVA_HOME"):
    java_exe = str(Path(os.environ["JAVA_HOME"]) / "bin" / "java.exe")
if not java_exe:
    java_exe = shutil.which("java")
if not java_exe:
    raise RuntimeError("Set CLOUDADVISOR_JAVA_EXE or install JDK 21")
owlready2.JAVA_EXE = java_exe
```

The project-local temp path avoids a Windows sandbox temp path containing spaces and `#`, which HermiT rejected as a file URI during Step 01 verification. To load and reason over this model:

```python
from owlready2 import World, sync_reasoner

world = World()
onto = world.get_ontology(str(project_root / "ontology" / "cloudadvisor.owl")).load()
with onto:
    sync_reasoner([onto], infer_property_values=True)
```

Focused verification uses the standard-library `unittest` runner and the existing venv:

```powershell
.\.venv\Scripts\python.exe .\tests\test_ontology.py
```

The actual HermiT output is recorded in `work/step02_reasoner_results.json`. All reasoner temp files remain under `work/tmp`.

## Protégé check

The project owner reports manually opening the ontology, checking its class hierarchy and logical axioms, starting HermiT, running classification and service recommendation queries, changing an input fact, and restoring the original ontology. These are owner-performed checks, not independent Codex GUI tests.

To inspect it manually:

1. Open Protégé 5.6.9 and choose **File → Open**.
2. Select `ontology/cloudadvisor.owl` from the project directory.
3. Start HermiT from **Reasoner → HermiT → Start reasoner**.
4. Open the DL Query tab and run the Manchester expressions in `queries.md`.
5. For a change demonstration, remove `req_event_driven_functions` from `event_driven_application`'s asserted `hasRequirement` values, stop and restart the reasoner, then rerun the Lambda query. The changed application should no longer appear. Do not save this demonstration edit over the source ontology.
