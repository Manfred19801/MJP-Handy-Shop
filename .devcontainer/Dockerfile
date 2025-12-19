# Devcontainer Dockerfile based on Ubuntu 24.04
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       python3 python3-venv python3-pip git curl build-essential ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Ensure pip is recent
RUN python3 -m pip install --upgrade pip

WORKDIR /workspace
