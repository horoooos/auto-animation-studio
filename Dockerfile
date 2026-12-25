FROM python:3.12-slim-bookworm
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1
WORKDIR /studio
RUN apt-get update && apt-get install -y --no-install-recommends libegl1 libgl1 fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m piper_tts.download_voices --download-dir voices ru_RU-dmitri-medium ru_RU-denis-medium ru_RU-irina-medium ru_RU-ruslan-medium
COPY art.py identity.py editor.py sound.py cloud.py .
# Keep the original Piper build independent of the optional Tiny Voca files.
# Explicitly stage the pinned x86_64 CPU runtime and model only for a canary.
ARG STUDIO_BUILD_TINY_VOCA=0
RUN case "$STUDIO_BUILD_TINY_VOCA" in \
      0) : ;; \
      1) test "$(uname -m)" = x86_64 \
         && pip install --no-cache-dir 'tiny-voca-ru==0.2.3' 'onnxruntime==1.32.0' \
         && python -c "from sound import install_tiny_voca; install_tiny_voca()" ;; \
      *) echo 'STUDIO_BUILD_TINY_VOCA must be 0 or 1' >&2; exit 64 ;; \
    esac
ENV STUDIO_SHORT_TTS=piper
USER 10001
CMD ["python","cloud.py"]
