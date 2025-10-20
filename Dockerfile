# Base: Python 3.12 slim
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Cài dependencies cơ bản
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Cài Python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ mã nguồn từ thư mục hiện tại của bạn (.) vào thư mục /app trong container.
COPY . .

# Command mặc định (Modal sẽ override khi chạy)
CMD ["python", "modal_app.py"]
