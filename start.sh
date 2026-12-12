#!/bin/sh
# Starts the API and then the frontend.

# "&" runs the API in the background, so the script carries on to the next line.
# 127.0.0.1 means only programs on the same machine (or container) can reach it.
uv run uvicorn backend.main:app --host 127.0.0.1 --port 8000 &

# Render sets PORT. If it is not set, use 8501.
# "exec" hands the script's process to Streamlit, so a "stop" signal reaches it.
exec uv run streamlit run frontend/app.py \
    --server.address 0.0.0.0 \
    --server.port "${PORT:-8501}" \
    --server.headless true \
    --browser.gatherUsageStats false
