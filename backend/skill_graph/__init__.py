"""
Skill Graph System — Infrastructure Package
============================================
A fully self-contained Directed Acyclic Graph (DAG) system for managing
ML/Data Science learning skills, challenges, and adaptive knowledge tracing.

Sub-modules:
  - graph        : DAG engine (nodes, edges, traversal, validation)
  - challenges   : Challenge definitions, test-case runner, hint system
  - ml_layer     : BKT knowledge tracing, adaptive difficulty, recommender
  - models       : Pydantic schemas for the entire domain
  - seed_data    : Pre-built ML/Data Science skill graph & challenge bank
  - router       : FastAPI router (import & mount in main.py when ready)
"""
