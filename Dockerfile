FROM python:3.12-slim-bookworm
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1
WORKDIR /studio
RUN apt-get update && apt-get install -y --no-install-recommends libegl1 libgl1 fonts-dejavu-core && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m piper_tts.download_voices --download-dir voices ru_RU-dmitri-medium ru_RU-denis-medium ru_RU-irina-medium ru_RU-ruslan-medium
COPY art.py identity.py editor.py sound.py cloud.py .
# Stage the checked assets at build time, but keep the deployed backend opt-in.
# egnch/tiny-voca-ru (Apache-2.0), egnch/tiny-voca-ru-dataset (CC BY 4.0).
RUN pip install --no-cache-dir 'tiny-voca-ru==0.2.3' \
 && python -c "from sound import install_tiny_voca; install_tiny_voca()"
ENV STUDIO_SHORT_TTS=piper
USER 10001
CMD ["python","cloud.py"]
