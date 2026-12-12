FROM python:3.12-slim
WORKDIR /srv
COPY index.html server.py portada.png ./
RUN mkdir /data
EXPOSE 80
CMD ["python", "-B", "server.py"]
