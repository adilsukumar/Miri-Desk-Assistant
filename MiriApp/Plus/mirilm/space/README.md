---
title: MiriLM Adapter Test
sdk: gradio
sdk_version: 6.34.0
python_version: "3.10"
app_file: app.py
---
# MiriLM private inference

This Gradio app loads a Qwen3 4B LoRA adapter on ZeroGPU. It runs one request at a time. The optional history input takes a JSON array of up to four user and assistant pairs. Responses are plain text. Keep personal information out of evaluation prompts.

The Space serves the adapter only. No vault access, device tools, automatic training or fallback providers are included. Keep the repository private. The hosting provider processes the supplied messages and model files.
