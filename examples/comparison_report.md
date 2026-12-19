# Two roles compared against one resume

| Rank | Role | Overall | Text similarity | Technical coverage | Missing required mentions |
|---:|---|---:|---:|---:|---|
| 1 | Backend developer | 47.3% | 37.2% | 62.5% | AWS, REST API |
| 2 | Embedded systems developer | 11.7% | 6.2% | 20.0% | Embedded C, SPI, UART |

**Prioritize the backend application.** The resume connects Python, FastAPI and PostgreSQL to sensor validation and describes packaging the same service with Docker. Check whether its interface was REST-based before adding that detail. Kubernetes is preferred and unmentioned.

**For embedded systems**, Python is a preferred match. Processing sensor readings in a service does not demonstrate firmware or hardware testing. If you worked on the device itself, name the interface, board and task you actually handled. Otherwise a small UART sensor project would address a required gap. Git is preferred. GitHub Actions does not by itself establish how you used Git.

**One Projects edit** — Replace “Packaged the service with Docker and set up CI/CD in GitHub Actions” with “Packaged the sensor validation service with Docker and configured CI/CD in GitHub Actions.”

Each row uses 60% text similarity and 40% technical coverage. The vocabulary and number of skills differ by role. These figures measure document overlap and cannot predict selection.
