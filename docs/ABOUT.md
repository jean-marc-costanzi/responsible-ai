# Responsible Use of AI Coding Agents in Bioinformatics Research (Oslo Bioinformatics Workshop Week 2026)

## Description

AI coding agents are increasingly part of everyday research programming, but researchers often use them through a browser chat window and copy code back and forth. This hands-on workshop teaches researchers how to develop analysis code more efficiently with AI coding agents in their editor. Participants use agents to create and modify scripts and run and test code, while using Git to review and track changes.

Participants build a small pipeline to characterise, analyse and visualise public genomic data. The session starts from a written specification and works through implementation, version control, unit testing, and validation against real data. The pipeline is built from modular scripts, in Python or R, that also call an external command-line tool, chained with a shell script. Agent-assisted code review is demonstrated.

The workshop emphasises responsible use: documenting assumptions and the software environment, keeping agent-generated changes reviewable in Git, checking generated code against results that can be independently verified, and understanding what should not be sent to an external service. Exercises use public data; working with restricted data is also covered. Participants leave with working code and practices that generalise to other datasets.

## Learning outcomes

After attending this workshop, participants are able to:

- Use an AI coding agent from an IDE, working directly on files in a Git repository rather than through a browser chat window.
- Write a specification an agent can work from: the inputs, the outputs, and the required processing steps.
- Use Git to keep agent-generated work reviewable: task-sized commits, reading diffs before accepting them, and discarding changes that do not work out.
- Test and validate AI-generated code, including code that calls an external command-line tool.
- Describe how an AI agent can support code review while retaining human responsibility for scientific and technical decisions.
- Describe examples of practical limitations of AI coding agents.
- Outline ways to work with an agent when data cannot be shared with it, using specifications, schemas and synthetic data.
- Describe considerations for using coding agents over SSH on an HPC system or inside a secure environment such as TSD.

## Prerequisites

Participants should be comfortable with the command line, basic Git, and Python or R. No prior experience with AI coding agents or the tutorial analyses is required.

Before the workshop, install and test Git, Python or R, and VS Code with a coding agent (or another suitable editor). Exercises use a Unix-style shell; Windows users should install WSL2. Contact your IT support if you need help installing software on an institution-managed laptop.

For UiO students and staff, the suggested setup is VS Code with Cline connected to GPT UiO using a personal API key. Follow UiO’s AI guidance: https://www.uio.no/english/services/it/ai/index.html . Request personal API access in advance: https://www.uio.no/tjenester/it/ki/gpt-uio/hjelp/api/bestilling-av-tilgang-til-gpt-uio-api.html . Participants from other institutions should follow their institution’s guidance and arrange working access to a coding agent.

Dataset links and setup instructions will be sent in advance. An optional online help session with software installation will be arranged the week before the workshop.

## Target audience

MSc and PhD students, postdoctoral researchers, research engineers, and bioinformaticians who write or maintain analysis scripts, pipelines, or small research software packages. Especially relevant for researchers who have tried AI coding tools in a browser and want to use them from an IDE instead, and for those working with data that cannot be shared with external services.
