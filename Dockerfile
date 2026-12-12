FROM python:3.12-slim

# Copy the uv program from its official image. The version is pinned.
COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /uvx /bin/

WORKDIR /app

# Leave out the development packages, such as pytest.
ENV UV_NO_DEV=1

# Install the packages before copying the code. Docker then reuses this step
# until pyproject.toml or uv.lock changes.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-install-project

COPY . .

# The packages are already installed, so "uv run" must not install at startup.
ENV UV_NO_SYNC=1

CMD ["./start.sh"]
