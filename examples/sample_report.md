# Backend developer — Resume-to-job match

**Overall match 47.3%** · Your strongest evidence is the Python service that validates sensor readings. It uses four of the six required technologies. The description leaves open how clients called the service and where you ran it.

| Measure | Result | Weight |
|---|---:|---:|
| Text similarity | 37.2% | 60% |
| Technical coverage | 62.5% | 40% |
| Professional keywords | 50.0% | Diagnostic only |

## What the documents show

- **Required matches** include Python, FastAPI, PostgreSQL and Docker. The job also prefers GitHub Actions, which you used for CI/CD.
- **Missing mentions** include AWS and REST API from the required list, plus Kubernetes from the preferred list.
- **Shared phrases** include data validation and unit testing. Monitoring and incident response are absent. Writing testing documentation is evidence of documentation work. Clarify what you tested with pytest before claiming broader test ownership.

## What to change first

1. **Lead the Projects section with the service.** Connect validation, persistence and packaging to one concrete task. Keep pytest and GitHub Actions in an adjacent bullet.
2. **Check the interface.** Did the service expose REST endpoints for sensor readings? If so, describe one operation you implemented. FastAPI alone does not establish a REST design.
3. **Separate deployment experience from learning plans.** If you deployed the service on AWS, name the service and your responsibility. Otherwise, practice deploying a synthetic test service and monitoring failures before adding that experience. Kubernetes can come later.

## Bullet edit

**Before** — “Built a Python service with FastAPI and PostgreSQL to validate sensor readings.”

**After** — “Built a Python service with FastAPI and PostgreSQL to validate sensor readings and packaged it with Docker.”

The packaging detail comes from the final resume sentence. There is no evidence for a latency improvement or a deployment scale.

## Assessment

Start with the interface question. It may reveal relevant experience you already have. The score combines pairwise TF-IDF cosine similarity and recognized technical coverage. It measures wording and mentions, cannot verify proficiency, and does not predict an ATS result or hiring outcome.
