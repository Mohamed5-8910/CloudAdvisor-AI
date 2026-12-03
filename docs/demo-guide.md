# CloudAdvisor AI Demo Guide

## 1. Open and reason over the ontology in Protégé

1. Start Protégé 5.6.9.
2. Choose **File → Open** and open `ontology/cloudadvisor.owl` from the project folder.
3. In **Reasoner**, select **HermiT**, then choose **Start reasoner**.
4. Confirm that the ontology is consistent and inspect the inferred application classes in the class hierarchy/individual views.

The ontology IRI is `http://example.org/cloudadvisor.owl`; its entities are in `http://example.org/cloudadvisor.owl#`. The queries in `ontology/queries.md` use `:` as the default prefix. If the Protégé Prefixes view shows a different prefix for this namespace, substitute it in the query expressions.

## 2. Run DL Queries

Open the **DL Query** tab and run representative expressions from `ontology/queries.md`, for example:

```text
:StaticWebsite
:Application and :recommendedService value :AmazonS3
:Application and :recommendedService value :AWSLambda
:Application and :recommendedService some :CloudService
```

Show the returned individuals and explain which input requirements and class restrictions entail the result. The recorded expected and automated actual individuals are in `ontology/queries.md` and `docs/test-results.md`.

## 3. Change one fact and restore the original

Use a copy so the authoritative file is preserved:

1. In Protégé, choose **File → Save As** and save a demonstration copy under `work/cloudadvisor-demo.owl`.
2. In the copy, select `event_driven_application` and remove its asserted `hasRequirement` value `req_event_driven_functions`.
3. Stop and restart HermiT so it reasons over the changed facts.
4. Rerun `:Application and :recommendedService value :AWSLambda`. `event_driven_application` should no longer be returned. Its independent Amazon DynamoDB and Amazon S3 recommendations remain.
5. Close the demonstration copy without saving further changes to the authoritative ontology. Reopen `ontology/cloudadvisor.owl` and confirm it remains unchanged.

The project owner reports having completed the Protégé reasoning, query, fact-change, and restoration checks. This guide makes the steps repeatable for the live presentation.

## 4. Run and demonstrate the Streamlit application

From PowerShell in the project root:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. Demonstrate:

1. **Static website:** select Static Website, No Database, and Global Content Delivery. Analyze. Expected services: Amazon S3 and Amazon CloudFront.
2. **Containerized e-commerce:** select Containerized Application and Relational Database, then enable Object Storage, Global Content Delivery, and Load Balancing. Analyze. Expected services: Amazon ECS with AWS Fargate, Amazon RDS, Amazon S3, Amazon CloudFront, and Elastic Load Balancing.
3. **Dynamic reanalysis:** change the application to Event-driven Application and the database to Key-value Database; keep the additional requirements selected. Analyze again. Expected services: AWS Lambda, Amazon DynamoDB, Amazon S3, and Amazon CloudFront. ECS, RDS, and Elastic Load Balancing should disappear. Load balancing is not recommended for the event-driven workload under the current academic ontology.

Use the reasoning explanation to show asserted requirement facts, inferred application classes, and the corresponding `recommendedService value` axioms. The app labels the architecture overview as conceptual; its category groupings do not claim to be reasoner-inferred network topology.
