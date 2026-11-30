FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y ffmpeg python3 && \
    apt-get clean

COPY server.py /app/server.py

WORKDIR /app

EXPOSE 10000

CMD ["python3", "server.py"]
