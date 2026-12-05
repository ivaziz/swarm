# Reference platform for bit-identical logs (ENVIRONMENT_PLAN §4 step 5, §5.3; DECISION_LOG 32).
# Official CPython image, pinned by digest (tag python:3.14-slim = Python 3.14.10, linux/amd64 is the reference).
# Build and run from code/:
#   docker build --platform linux/amd64 -t swarm-ref .
#   docker run --rm --platform linux/amd64 swarm-ref
FROM python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

ENV PYTHONHASHSEED=0 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 \
    PYTHONPATH=/work/src \
    SWARMSIM_REFERENCE_PLATFORM=1

WORKDIR /work
COPY requirements/research.lock requirements/research.lock
RUN pip install --require-hashes -r requirements/research.lock
COPY . .

CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"]
