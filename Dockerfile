FROM python:3.11-slim

WORKDIR /app

RUN pip install --upgrade pip -i https://mirrors.aliyun.com/pypi/simple/

COPY requirements.txt .

RUN pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

COPY . .

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]