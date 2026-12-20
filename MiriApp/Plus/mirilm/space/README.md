---
title: MiriLM Adapter Test
sdk: gradio
sdk_version: 6.34.0
python_version: "3.10"
app_file: app.py
---
# MiriLM private inference

This Gradio app loads a Qwen3 4B LoRA adapter on ZeroGPU. The V2 configuration uses the same pinned base revision and FP16 precision as the Kaggle trial. Ask Miri keeps the last four exchanges in Gradio session state. Clear chat resets the conversation. The visible answer box shows the latest response.

For reproducible, separate requests use Independent benchmark or the `/answer` API. Its optional history input takes a JSON array of up to four user and assistant pairs. Responses are returned as complete plain text. Keep personal information out of evaluation prompts.

The Space serves the adapter only. No vault access, device tools, automatic training or fallback providers are included. Keep the repository private. The hosting provider processes the supplied messages and model files.
