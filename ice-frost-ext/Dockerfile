# The production line (src/Linea.lf + KafkaBridge) on the local stack. Build context: the repository root
# (Linea.lf uses ../ice-frost, ../kafka, ../ros_bridge, ../utils). Service frost-ext of docker-compose.yml.
# Two stages: compilers, Java (lfc) and git only in the build stage; the image keeps Python, the venv and the
# compiled line.

# --- build ---------------------------------------------------------------------------------------------------
FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS build
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PATH=/venv/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl git gcc g++ make cmake openjdk-17-jre-headless \
    && rm -rf /var/lib/apt/lists/*
# a new version needs its sha256 too: the "digest" of the asset in the GitHub release
ARG LFC_VERSION=0.13.0
ARG LFC_SHA256=175784319935e388a5ebe44f33dc4e3367eed9f24d071c82af8b50afe013a1c2
RUN curl -fsSL -o /tmp/lfc.tgz https://github.com/lf-lang/lingua-franca/releases/download/v${LFC_VERSION}/lf-cli-${LFC_VERSION}-Linux-x86_64.tar.gz \
    && echo "${LFC_SHA256}  /tmp/lfc.tgz" | sha256sum -c - \
    && tar xzf /tmp/lfc.tgz -C /opt && rm /tmp/lfc.tgz \
    && ln -s /opt/lf-cli-${LFC_VERSION}-Linux-x86_64/bin/lfc /usr/local/bin/lfc
RUN python -m venv /venv

WORKDIR /app
COPY ice-frost-ext/requirements.txt ice-frost-ext/
RUN pip install -r ice-frost-ext/requirements.txt

COPY ice-frost ice-frost
# only the contract: never a local kafka/client.properties with credentials
COPY kafka/contract.json kafka/
COPY ros_bridge ros_bridge
COPY utils utils
# the normal recipe: the students' copy (studenti/ is mounted at run time) replaces it when it is right
COPY studenti/ricetta.yml studenti/ricetta.yml
COPY ice-frost-ext ice-frost-ext
# lf-packages is a symlink, left out of the build context (.dockerignore: Docker Desktop cannot read it when the
# installer clones on a Windows folder, or it is a plain text file there): recreated here
RUN rm -rf ice-frost-ext/lf-packages && ln -s ../ice-frost/lf-packages ice-frost-ext/lf-packages

WORKDIR /app/ice-frost-ext
# the scheduler files from the normal recipe (../studenti/ricetta.yml): never out of date in the image
RUN python script/ricetta.py && lfc src/Linea.lf

# --- run -----------------------------------------------------------------------------------------------------
FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH=/venv/bin:$PATH
COPY --from=build /venv /venv
COPY --from=build /app /app
# the students' engine: checks and applies their files at every start (after the line: editing it never recompiles)
COPY motore_studenti /app/motore_studenti
# pristine run configuration, scheduler files (normal recipe) and Kairos poses: motore_studenti/avvia_comanda.py
# starts from these at every start. Not root: the user "app" can write only the four files avvia_comanda.py
# writes; the code stays root's, read only.
ARG WRITTEN="/app/ice-frost-ext/resources/linea.yml /app/ice-frost-ext/resources/motore/ricetta_compiti.yml \
             /app/ice-frost-ext/resources/motore/ricetta_piano.json /app/ros_bridge/kairos_waypoints.json"
RUN mkdir /app/originali && cp $WRITTEN /app/originali/ \
    && useradd --system --no-create-home app \
    && chown app $WRITTEN
USER app
WORKDIR /app/ice-frost-ext
# studenti/ is mounted at /app/studenti (docker-compose.yml). The students' comanda.py and ricetta.yml applied
# (never fatal) and then checked again at every save (--guarda, in the background: the same log), waits for ICE
# Teach (Unity) on Kafka, then runs the line in real time until the recipe is done (at most 2 h, the Linea.lf
# timeout). Then the container stays up (wait: --guarda never ends), so saves are still checked for the rest of
# the lesson.
CMD ["sh", "-c", "python /app/motore_studenti/avvia_comanda.py; python /app/motore_studenti/avvia_comanda.py --guarda & python script/wait_unity.py && python src-gen/Linea/Linea.py --fast false; echo 'la produzione è finita: per ripartire chiudi e riapri ICE Teach'; wait"]
