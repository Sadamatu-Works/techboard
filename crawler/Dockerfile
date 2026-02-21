FROM python:3.9-slim

WORKDIR /app

# 必要なパッケージをインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# プログラムをコピー
COPY main.py .

# 実行
CMD ["python", "main.py"]