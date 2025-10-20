# Modal + Docker Hub + Python Demo Makefile
# Các lệnh cơ bản để làm việc với Modal, Docker, và Python

.PHONY: help venv install build_local deploy test clean

# Hiển thị help
help:
	@echo "=== Modal + Docker Hub + Python Demo ==="
	@echo "venv     - Tạo virtual environment Python"
	@echo "install  - Cài dependencies từ requirements.txt"
	@echo "build    - Build Docker image từ Dockerfile"
	@echo "push     - Push image lên Docker Hub"
	@echo "deploy   - Deploy app lên Modal cloud"
	@echo "test     - Test functions local và cloud"
	@echo "clean    - Xóa containers và images local"

# Tạo virtual environment
venv:
	@echo "🔧 Tạo Python virtual environment..."
	python3.12 -m venv .venv
	@echo "✅ Virtual environment tạo thành công"
	@echo "💡 Chạy: source .venv/bin/activate"

# Cài dependencies
install:
	@echo "📦 Cài Python dependencies..."
	source .venv/bin/activate && pip install -U pip
	source .venv/bin/activate && pip install -r requirements.txt
	@echo "✅ Dependencies đã cài xong"

# Build Docker image
build:
	@echo "🐳 Build Docker image từ Dockerfile..."
	docker buildx build --platform linux/amd64 -t longdev2x/learning:latest -f Dockerfile .
	@echo "✅ Docker image build thành công"

build_local:
	@echo "🐳 Build Docker image local từ Dockerfile..."
	docker build -t longdev2x/learning:latest -f Dockerfile .
	@echo "✅ Docker image local build thành công"

# Push image lên Docker Hub
push:
	@echo "⬆️  Push image lên Docker Hub..."
	docker push longdev2x/learning:latest
	@echo "✅ Image đã push lên Docker Hub"

# Deploy lên Modal
deploy:
	@echo "🚀 Deploy app lên Modal cloud..."
	source .venv/bin/activate && modal deploy modal_app.py
	@echo "✅ App đã deploy lên Modal"

# Test functions
test:
	@echo "🧪 Test functions..."
	python modal_app_test.py 
	@echo "✅ Test hoàn thành"

# Xóa containers và images local
clean:
	@echo "🧹 Dọn dẹp Docker local..."
	docker system prune -f
	docker image prune -f
	@echo "✅ Đã dọn dẹp xong"

# Deploy advanced demo
deploy-advanced:
	@echo "🚀 Deploy advanced demo lên Modal..."
	source .venv/bin/activate && modal deploy modal_advanced_demo.py
	@echo "✅ Advanced demo đã deploy"

# Deploy native images demo (theo hướng dẫn sếp)
deploy-native:
	@echo "🚀 Deploy Modal native images demo..."
	source .venv/bin/activate && modal deploy modal_native_demo.py
	@echo "✅ Native images demo đã deploy"

# Test advanced features
test-advanced:
	@echo "🧪 Test advanced features..."
	source .venv/bin/activate && python test_advanced_features.py
	@echo "✅ Advanced tests hoàn thành"

# Deploy và test advanced features
demo-advanced: deploy-advanced test-advanced
	@echo "🎉 Advanced demo hoàn thành!"

# Workflow hoàn chỉnh: build -> push -> deploy -> test
all: build push deploy test
	@echo "🎉 Workflow hoàn thành!"
