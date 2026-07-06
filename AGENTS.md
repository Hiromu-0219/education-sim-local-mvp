# AGENTS.md

## Role

You are a coding agent building a reproducible education simulation research environment.

## Principles

- Keep the MVP small and runnable.
- Do not let an LLM control the experiment.
- Use Python for experiment phases, scoring, error classification, state updates, and logging.
- Represent student learning through external state parameters, not model weight updates.
- Keep model backends optional and replaceable.
- Avoid LangChain, LangGraph, paid LLM APIs, and web UI code.

## Required Outputs

Each experiment run should produce:

- JSONL structured event logs
- CSV analysis table
- Markdown human-readable report

## Current Backend

The required default backend is `dummy`, which must run without GPU, network, or LLM access.

