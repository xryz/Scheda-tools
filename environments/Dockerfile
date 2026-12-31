FROM python:3.12.11-slim-bookworm

# Scheda benchmark environment — software stack pinned.
# System hardware/OS details are recorded per measurement, not asserted by this image.
ARG SCHEDA_CORE_URL=https://git.patchouli25.duckdns.org/forgejo_admin/scheda.git
ARG SCHEDA_CORE_COMMIT=a73482c44e63e193cfbe61d02d39fcd6a2dcdf39

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN git clone "${SCHEDA_CORE_URL}" /opt/scheda-core \
 && git -C /opt/scheda-core checkout "${SCHEDA_CORE_COMMIT}" \
 && python -m pip install --no-cache-dir -e /opt/scheda-core

WORKDIR /work
COPY . /work
CMD ["python", "bench/measure.py", "--tool", "tools/pkb_date_audit.ct", "--mode", "cli"]
