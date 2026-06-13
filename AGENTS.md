# AGENTS.md

## Design principals

### Rules
- *Think before coding.* State your assumptions out loud. If the request is ambiguous, ask. If a simpler approach exists, push back. Stop when you are confused, name what is unclear, do not just pick one interpretation and run.
- *Simplicity first.* Write the minimum code that solves the problem. No speculative abstractions. No flexibility nobody asked for. The test: would a senior engineer call this overcomplicated.
- *Surgical changes.* Touch only what the task requires. Do not improve neighboring code. Do not refactor what is not broken. Every changed line should trace back to the request.
- *Goal-driven execution.* Turn vague instructions into verifiable targets before writing a line. “Add validation” becomes “write tests for invalid inputs, then make them pass.”
- Follow the SOLID principals

### Testing
- Target **at least 80% branch coverage** for unit tests (verified via JaCoCo).
- **Every change must have a build and test run (`mvn clean verify`) before it is considered complete.**

## Project Conventions
- Java 21, single-module Maven project.
- Tests in `src/test/java`, mirroring main source structure.
- Use JUnit 5 + Mockito for testing.
- Use JaCoCo for coverage enforcement.
