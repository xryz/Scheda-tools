FROM python:3.12.11-slim-bookworm

# ClearText benchmark environment — software stack pinned.
# System hardware/OS details are recorded per measurement, not asserted by this image.
ARG CLEARTEXT_CORE_URL=https://git.patchouli25.duckdns.org/forgejo_admin/cleartext.git
ARG CLEARTEXT_CORE_COMMIT=6c019fe44e63e193cfbe61d02d39fcd6a2dcdf39

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN git clone "${CLEARTEXT_CORE_URL}" /opt/cleartext-core \
 && git -C /opt/cleartext-core checkout "${CLEARTEXT_CORE_COMMIT}" \
 && python -m pip install --no-cache-dir -e /opt/cleartext-core

WORKDIR /work
COPY . /work
CMD ["python", "bench/measure.py", "--tool", "tools/pkb_date_audit.ct", "--mode", "cli"]
