import modal
from typing import Dict, Any

# # chỉ định image từ Docker Hub
# image = modal.Image.from_registry("longdev2x/learning:1.2") #user/repo:tag
# build từ Dockerfile local
image = modal.Image.from_dockerfile("./Dockerfile")

# tạo app
app = modal.App("learning_app")
# shảre volume
volume = modal.Volume.from_name("demo-shared-data", create_if_missing=True)

# import function
from modal_functions.repo import sum_numbers, download_and_check_file


# Đăng ký functions với app
@app.function(image=image)
def sum_numbers_decorated(a: int, b: int):
    return sum_numbers(a, b)

# gpu, cpu, ram...
@app.function(
    image=image,
    gpu="T4:1",
    cpu=4,
    memory=8192,
    timeout=300,
    volumes={"/data": volume}
)
def gpu_task_example(content: str, url: str) -> Dict[str, Any]:
    return {"content": content, "url": url}

# Download video with shared volume
@app.function(
    image=image,
    volumes={"/data": volume},
)
def download_video(url: str) -> Dict[str, Any]:
    return download_and_check_file(url, volume_path="/data")

# Queue
@app.function(
    image=image,
    max_containers=2,
    retries=2,
    timeout=300
)
def queue_task_example(item_id: int) -> str:
    import time
    print(f"Start task {item_id}")
    time.sleep(2)
    print(f"End task {item_id}")
    return f"Processed item {item_id}"