"""Run fresh HermiT reasoning for one CloudAdvisor assessment."""

from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path
from typing import Any

import owlready2
from owlready2 import World, sync_reasoner


ROOT = Path(__file__).resolve().parent
ONTOLOGY_FILE = ROOT / "ontology" / "cloudadvisor.owl"
REASONER_TEMP = ROOT / "work" / "tmp"


def _resolve_java_executable() -> Path:
    """Resolve Java from explicit config, JAVA_HOME, the verified Windows JDK path, then PATH."""
    configured = os.environ.get("CLOUDADVISOR_JAVA_EXE")
    if configured:
        return Path(configured)

    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        for name in ("java.exe", "java"):
            candidate = Path(java_home) / "bin" / name
            if candidate.is_file():
                return candidate

    verified_windows_default = Path(r"C:\Program Files\Java\jdk-21\bin\java.exe")
    if verified_windows_default.is_file():
        return verified_windows_default

    path_java = shutil.which("java") or shutil.which("java.exe")
    if path_java:
        return Path(path_java)

    return verified_windows_default


JAVA_EXE = _resolve_java_executable()

# The labels map form choices to asserted ontology facts only. Service
# recommendations and classifications always come from HermiT.
APPLICATION_FACTS = {
    "Static Website": "req_static_website_hosting",
    "Containerized Application": "req_containerized_workload",
    "Event-driven Application": "req_event_driven_functions",
    "Application requiring OS control": "req_operating_system_control",
}
DATABASE_FACTS = {
    "No Database": None,
    "Relational Database": "req_relational_database",
    "Key-value Database": "req_key_value_database",
}
ADDITIONAL_FACTS = {
    "Object Storage": "req_object_storage",
    "Global Content Delivery": "req_global_content_delivery",
    "Load Balancing": "req_load_balancing",
}
REQUIREMENT_LABELS = {
    "req_static_website_hosting": "Static website hosting",
    "req_containerized_workload": "Containerized workload",
    "req_event_driven_functions": "Event-driven functions",
    "req_operating_system_control": "Operating system control",
    "req_relational_database": "Relational database",
    "req_key_value_database": "Key-value database",
    "req_object_storage": "Object storage",
    "req_global_content_delivery": "Global content delivery",
    "req_load_balancing": "Load balancing",
}
CLASSIFICATION_NAMES = (
    "StaticWebsite",
    "ContainerizedApplication",
    "EventDrivenApplication",
    "VirtualServerApplication",
    "RelationalDatabaseApplication",
    "KeyValueDatabaseApplication",
    "ObjectStorageApplication",
    "GlobalContentDeliveryApplication",
    "LoadBalancedApplication",
)
SERVICE_PRESENTATION = {
    "ComputeService": ("⚙️", "Compute", "Runs application code, functions, or container workloads."),
    "StorageService": ("🗄️", "Storage", "Stores application objects and static files."),
    "DatabaseService": ("▦", "Database", "Provides managed relational or key-value data storage."),
    "NetworkingService": ("🌐", "Networking", "Supports content delivery or traffic distribution."),
}
SERVICE_DESCRIPTIONS = {
    "AmazonS3": "Object storage for static site assets and application files.",
    "AmazonEC2": "Virtual servers with operating system control.",
    "AmazonECSWithAWSFargate": "Container orchestration with serverless compute management.",
    "AWSLambda": "Runs event-driven functions without managing servers.",
    "AmazonRDS": "Managed relational database service.",
    "AmazonDynamoDB": "Managed key-value and document database.",
    "AmazonCloudFront": "Global content delivery network for low-latency distribution.",
    "ElasticLoadBalancing": "Distributes incoming traffic across supported workloads.",
}


class ReasoningError(RuntimeError):
    """Raised when the ontology cannot be loaded or reasoned over."""


def _fact_names(application_type: str, database_type: str, additional_requirements: list[str]) -> list[str]:
    if application_type not in APPLICATION_FACTS:
        raise ValueError(f"Unsupported application type: {application_type}")
    if database_type not in DATABASE_FACTS:
        raise ValueError(f"Unsupported database type: {database_type}")
    unknown = sorted(set(additional_requirements) - ADDITIONAL_FACTS.keys())
    if unknown:
        raise ValueError(f"Unsupported additional requirement(s): {', '.join(unknown)}")
    names = [APPLICATION_FACTS[application_type]]
    database_fact = DATABASE_FACTS[database_type]
    if database_fact:
        names.append(database_fact)
    names.extend(ADDITIONAL_FACTS[label] for label in additional_requirements)
    return list(dict.fromkeys(names))


def _display_label(individual: Any) -> str:
    label = getattr(individual, "label", None)
    return str(label[0]) if label else individual.name


def analyze_project(
    project_name: str,
    application_type: str,
    database_type: str,
    additional_requirements: list[str] | None = None,
) -> dict[str, Any]:
    """Assert selected requirement facts in a fresh World and return HermiT inferences."""
    additional_requirements = list(additional_requirements or [])
    fact_names = _fact_names(application_type, database_type, additional_requirements)
    if not ONTOLOGY_FILE.is_file():
        raise ReasoningError(f"Authoritative ontology not found: {ONTOLOGY_FILE}")
    if not JAVA_EXE.is_file():
        raise ReasoningError(f"Configured Java executable not found: {JAVA_EXE}")

    REASONER_TEMP.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = str(REASONER_TEMP)
    owlready2.JAVA_EXE = str(JAVA_EXE)
    world = World()
    try:
        onto = world.get_ontology(str(ONTOLOGY_FILE)).load()
        with onto:
            application = onto.Application("cloudadvisor_assessment")
            application.applicationName = project_name.strip() or "Untitled Project"
            selected_requirements = [getattr(onto, name) for name in fact_names]
            application.hasRequirement.extend(selected_requirements)

        with onto:
            sync_reasoner([onto], infer_property_values=True, debug=0)

        inferred_types = [
            name for name in CLASSIFICATION_NAMES
            if getattr(onto, name) in application.is_a
        ]
        services = []
        for service in sorted(set(application.recommendedService), key=lambda item: item.name):
            category_class = next(
                (cls.name for cls in service.is_a if cls.name in SERVICE_PRESENTATION),
                "CloudService",
            )
            icon, category, _ = SERVICE_PRESENTATION.get(
                category_class, ("☁️", "Cloud", "Cloud service.")
            )
            evidence = []
            for class_name in inferred_types:
                inferred_class = getattr(onto, class_name)
                for axiom in inferred_class.is_a:
                    if (getattr(axiom, "property", None) == onto.recommendedService
                            and getattr(axiom, "value", None) == service):
                        evidence.append(class_name)
            services.append({
                "id": service.name,
                "name": _display_label(service),
                "category": category,
                "icon": icon,
                "description": SERVICE_DESCRIPTIONS.get(service.name, "AWS cloud service."),
                "explanation": (
                    "The reasoner inferred " + ", ".join(evidence)
                    + f"; the ontology axiom for that class entails recommendedService value {service.name}."
                    if evidence else "Inferred recommendedService relationship by HermiT."
                ),
                "supporting_classifications": evidence,
            })

        return {
            "project_name": project_name.strip() or "Untitled Project",
            "asserted_requirements": [
                {"id": fact.name, "label": REQUIREMENT_LABELS.get(fact.name, _display_label(fact))}
                for fact in selected_requirements
            ],
            "classifications": inferred_types,
            "services": services,
            "reasoner": "HermiT",
        }
    except Exception as exc:
        raise ReasoningError(f"HermiT reasoning failed: {exc}") from exc
    finally:
        world.close()

