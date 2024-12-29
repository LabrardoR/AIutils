FROM python:3.10-slim

WORKDIR /

COPY . .

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    build-essential \
    python3-dev \
    libffi-dev \
    libssl-dev \
    libgl1 \
    libqt5gui5 \
    libqt5widgets5 \
    libqt5core5a \
    libglib2.0-0 \
    libgl1 \
    fonts-dejavu \
    libx11-6 \
    libxext6 \
    libxcb1 \
    libxkbcommon-x11-0 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["python", "main.py"]