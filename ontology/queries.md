# DL Queries and reasoner results

Run HermiT in Protégé before querying: **Reasoner → HermiT → Start reasoner**. The ontology IRI is `http://example.org/cloudadvisor.owl`; the named entities use the `http://example.org/cloudadvisor.owl#` namespace. The queries below use Protégé's default prefix `:` for that namespace. If the Prefixes tab in a local Protégé installation displays another prefix for the same namespace, substitute that prefix. The local names below match the entity names in `cloudadvisor.owl`.

Queries use Manchester OWL Syntax in Protégé's DL Query tab. The expected and actual sets below were verified by the automated HermiT test run recorded in `work/step02_reasoner_results.json`. The project owner separately reports manually running classification and service recommendation queries in Protégé; Codex did not independently reproduce those UI actions.

| DL Query | Question answered | Automated expected and actual individuals |
|---|---|---|
| `:StaticWebsite` | Which applications have inferred static website type? | `static_portfolio_website` |
| `:ContainerizedApplication` | Which applications have inferred containerized type? | `containerized_ecommerce_application`, `incomplete_container_prototype` |
| `:EventDrivenApplication` | Which applications have inferred event-driven type? | `event_driven_application` |
| `:VirtualServerApplication` | Which applications have inferred virtual-server type? | `virtual_server_application` |
| `:Application and :hasRequirement some :RelationalDatabaseRequirement` | Which apps explicitly require a relational database? | `containerized_ecommerce_application`, `virtual_server_application` |
| `:Application and :hasRequirement some :KeyValueDatabaseRequirement` | Which apps explicitly require a key-value database? | `event_driven_application` |
| `:Application and :recommendedService value :AmazonS3` | Which apps have an S3 recommendation? | `static_portfolio_website`, `containerized_ecommerce_application`, `event_driven_application`, `virtual_server_application` |
| `:ContainerizedApplication and :hasRequirement some :LoadBalancingRequirement` | Which inferred containerized apps also request load balancing? | `containerized_ecommerce_application` |
| `:LoadBalancedApplication` | Which supported workloads qualify for load-balancing recommendation? | `containerized_ecommerce_application`, `virtual_server_application` |
| `:Application and :recommendedService some :CloudService` | Which apps have at least one derived recommendation? | All samples except `unspecified_application` |
| `:Application and :recommendedService value :AWSLambda` | Which apps currently have an inferred Lambda recommendation? | Before input change: `event_driven_application`; after removing its event-function requirement: no result |

## Complete automated recommendation results

| Application | Expected services | Actual HermiT services | Status |
|---|---|---|---|
| `static_portfolio_website` | Amazon S3 | Amazon S3 | Pass |
| `containerized_ecommerce_application` | Amazon CloudFront; Amazon ECS with AWS Fargate; Amazon RDS; Amazon S3; Elastic Load Balancing | Amazon CloudFront; Amazon ECS with AWS Fargate; Amazon RDS; Amazon S3; Elastic Load Balancing | Pass |
| `event_driven_application` | AWS Lambda; Amazon DynamoDB; Amazon S3 | AWS Lambda; Amazon DynamoDB; Amazon S3 | Pass |
| `virtual_server_application` | Amazon EC2; Amazon RDS; Amazon S3; Elastic Load Balancing | Amazon EC2; Amazon RDS; Amazon S3; Elastic Load Balancing | Pass |
| `incomplete_container_prototype` | Amazon ECS with AWS Fargate only | Amazon ECS with AWS Fargate only | Pass |
| `unspecified_application` | No currently derivable recommendation | No currently derivable recommendation | Pass |

## Input-change demonstration

1. With the original ontology, run `:Application and :recommendedService value :AWSLambda`. Automated actual result: `event_driven_application`.
2. In a fresh ontology copy/world, remove the `hasRequirement` assertion from `event_driven_application` to `req_event_driven_functions` and rerun HermiT.
3. Rerun the query. Automated actual result: no Lambda result. The application still has the independent Amazon DynamoDB and Amazon S3 recommendations.

Under the Open World Assumption, no query result means the current facts do not entail that relationship; it does not prove that an application can never use that service.
