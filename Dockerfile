# Ember runs inside a container and never touches the host.
# CPU-first. For an NVIDIA GPU build with:  --build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121
FROM python:3.12-slim

ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu
ARG WITH_LLM=0

RUN apt-get update && apt-get install -y --no-install-recommends \
        curl procps python3-tk tini \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1000 ember
WORKDIR /app

COPY requirements.txt requirements-llm.txt ./
RUN pip install --no-cache-dir torch --index-url ${TORCH_INDEX} \
 && pip install --no-cache-dir -r requirements.txt pytest httpx \
 && if [ "$WITH_LLM" = "1" ]; then pip install --no-cache-dir -r requirements-llm.txt; fi

COPY requirements-parents.txt ./
RUN if [ "$WITH_LLM" = "1" ]; then pip install --no-cache-dir -r requirements-parents.txt; fi

COPY ember ./ember
COPY tests ./tests
COPY tools ./tools

ENV EMBER_HOME=/data \
    EMBER_MODE=dev \
    EMBER_SECONDS_PER_DAY=60 \
    HF_HOME=/data/hf \
    EMBER_BASE_MODEL=newborn \
    PYTHONUNBUFFERED=1

RUN mkdir -p /data && chown ember:ember /data
USER ember
VOLUME ["/data"]
EXPOSE 8000

ENTRYPOINT ["tini", "--", "python", "-m", "ember"]
CMD ["run"]
