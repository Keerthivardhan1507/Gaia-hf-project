---
title: GAIA Text Research
sdk: gradio
sdk_version: 6.33.1
python_version: "3.13"
app_file: app.py
---

# GAIA text research

This Gradio app runs the text subset of the Agents Course benchmark with Groq,
DDGS and English Wikipedia. Set GROQ_API_KEY and APP_PASSWORD as Space secrets.
Sign in as owner using APP_PASSWORD. Search excerpts and candidate answers
are shared between authenticated sessions and may disappear on restart.
There is no automatic submission. Candidate counts measure coverage only.
