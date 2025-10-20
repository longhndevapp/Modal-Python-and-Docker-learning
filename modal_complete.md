1. Chạy Modal task với Docker image từ registry
    # Link: https://modal.com/docs/guide/existing-images

    # tạo app
    app = modal.App("count-name")
    
    <!-- # chỉ định image từ Docker Hub -->
    <!-- image = modal.Image.from_registry("longdev2x/learning:1.2") #user/repo:tag -->
    # tạo image từ Dockerfile 

    # Định nghĩa function
    @app.function(image=image)
    def test():
        return "Test define function"


2. cách cấu hình gpu, cpu, ram. Có yêu cầu minimum cpu v ram cho từng loại gpu không
    # Link: https://modal.com/docs/guide/gpu

    @app.function(
        image=image,
        gpu="H100:8",              # 8 GPU T4
        cpu=4,                 # 4 CPU cores
        memory=8192,           # 8GB RAM ( Khai báo theo đơn vị MB)
        timeout=300,           # 5 minutes timeout (khai báo s)
        volumes={"/data": volume}  # Mount volume nếu cần
    )

3. cách chạy task modal với paramaters
    # Link: https://modal.com/docs/guide/parametrized-functions#parametrized-functions

    # Khai báo hàm riêng lẻ
    def gpu_task(content: str, url: Stirng) -> Dict[str, Any]: #query params -> response Dict(key string, value Any)
    # Theo class 
    @app.cls()
    class MyClass:

        foo: str = modal.parameter()
        bar: int = modal.parameter(default=10)

        @modal.method()
        def baz(self, qux: str = "default") -> str:
            return f"({self.foo}, {self.bar}), with input qux={qux}"

    # Và gọi từ local :
    if __name__ == "__main__":
    # Lấy app đã deploy
    app = modal.App.lookup("ten")
    gpu_task = app.function("gpu_task")
    MyClass = app.cls("MyClass")

    result = gpu_task.remote("hello world", "https://example.com")

    obj = MyClass.remote(foo="Hello", bar=99)
    result = obj.baz.remote("World")
    print(result)

4. Quản lý tasks v queue trên model
    @app.function(
        image=image,
        concurrency_limit=10,    # Max tasks chạy song song
        retries=3,               # Retry tối đa 3 lần nếu lỗi
        timeout=300              # Giới hạn thời gian mỗi task (giây)
    )
5. Modal không hỗ trợ trực tiếp nhưng, có thể trả về được JSON theo Dict[str, Any]
    def download_and_check_file(url: str) -> Dict[str, Any]:
    ...
    return {
        "status": "ok",
        "message": "Có trả về josn với Dict[str, Any]"
    }

6. Cancel tasks
    # Linh: https://modal.com/docs/reference/modal.FunctionCall?utm_source#cancel

    download_and_check_file.cancel()

    # Nếu set download_and_check_file.cancel(terminate_containers=True) thì sẽ đóng luôn container và chuyển các task còn lại sang container khác (mở container mới)

7. Cấu hình bao nhiêu tasks chạy cùng 1 lúc ở mỗi queue và tất cả các queues

    # Link: https://modal.com/docs/guide/concurrent-inputs?utm_source

    @app.function()
    @modal.concurrent(max_inputs=120, target_inputs=100)  # Allow a 20% burst
    def my_function(input: str):
        ...

    # Như function trên sẽ cho phép container chạy function đó đồng thời song song tại 1 thời điểm ở mỗi queue 100 task, nhưgn có. hể bùng nổ lên 120. 
    # Modal tự mở thêm container nếu số lượng task nhiều hơn max_inputs của 1 queue (default == 1)

8. Shared Volum

    # Link: https://modal.com/docs/guide/volumes

    @app.function(
        image=image,
        volumes={"/data": volume},     # mount volume vào /data
    )
    def download_video(url: str):

    filename = os.path.basename(url)  # Lấy tên file từ URL
    file_path = f"/data/{filename}"

    # Kiểm tra xem file đã tồn tại chưa
    if os.path.exists(file_path):
        print(f"File {filename} đã có, bỏ qua tải.")
        return {"status": "cached", "file": filename}

    print(f"Bắt đầu tải {filename} ...")
    response = requests.get(url, stream=True)
    response.raise_for_status()

    # Ghi vào volume (shared)
    with open(file_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    # Flush dữ liệu để đảm bảo volume lưu lại
    volume.commit()

    print(f"[DONE] Tải xong {filename}")
    return {"status": "downloaded", "file": filename}


# Final:
    Để chạy test từ local
    => Lookup function
    https://modal.com/docs/reference/modal.Function#lookup
    

