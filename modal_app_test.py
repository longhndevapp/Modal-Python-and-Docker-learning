import modal

appName = "learning_app"
app = modal.App.lookup(appName)

# Import function đã deploy
sum_numbers = modal.Function.from_name(appName, "sum_numbers_decorated")
gpu_task = modal.Function.from_name(appName, "gpu_task_example")
download = modal.Function.from_name(appName, "download_video")
queue_task = modal.Function.from_name(appName, "queue_task_example")

# Test function
def test_all():
    """Test tất cả functions"""
    
    print("1. Sum test:", sum_numbers.remote(5, 10))
    
    print("2. GPU test:", gpu_task.remote("Test", "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/ForBiggerBlazes.mp4"))
    
    print("3. Download test:", download.remote("https://player.cloudinary.com/embed/?cloud_name=dvs0ya7zc&public_id=videos%2Flkslejctd0wguhhg9jej&profile=cld-default"))
    
    print("4. Queue test (parallel):")
    calls = [queue_task.spawn(i) for i in range(5)]
    results = [call.get() for call in calls]
    for r in results:
        print(f"   - {r}")

if __name__ == "__main__":
    test_all()