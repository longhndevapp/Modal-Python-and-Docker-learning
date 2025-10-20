import modal
from typing import Dict, Any
import os
import requests
from urllib.parse import urlparse, parse_qs, unquote

def sum_numbers(a: int, b: int):
    return a + b

def download_and_check_file(url: str, volume_path: str = "/data") -> Dict[str, Any]:
    print(f"Bắt đầu tải từ {url} ...")
    
    # Check nếu là Cloudinary player URL
    if "player.cloudinary.com" in url:
        return download_from_cloudinary(url, volume_path)
    
    # Direct download cho các URLs khác
    filename = os.path.basename(urlparse(url).path)
    
    # Fallback nếu không có filename
    if not filename or filename == '':
        filename = "video.mp4"
    
    file_path = os.path.join(volume_path, filename)
    
    # Check cache
    if os.path.exists(file_path):
        file_size = os.path.getsize(file_path)
        print(f"File {filename} đã có, bỏ qua tải.")
        return {
            "status": "cached",
            "file": filename,
            "path": file_path,
            "size_mb": round(file_size / 1024 / 1024, 2)
        }
    
    # Download
    print(f"Bắt đầu tải {filename} ...")
    
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        file_size = os.path.getsize(file_path)
        print(f"[DONE] Tải xong {filename} ({file_size / 1024 / 1024:.2f} MB)")
        
        return {
            "status": "downloaded",
            "file": filename,
            "path": file_path,
            "size_mb": round(file_size / 1024 / 1024, 2)
        }
        
    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "message": "Connection timeout - URL may be blocked or slow"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
    

def download_from_cloudinary(player_url: str, volume_path: str) -> Dict[str, Any]:
    """
    Download video từ Cloudinary player URL
    
    Args:
        player_url: URL dạng https://player.cloudinary.com/embed/?cloud_name=...
        volume_path: Path để lưu file
    
    Returns:
        Dict với status và file info
    """
    
    print("Phát hiện Cloudinary URL, đang parse...")
    
    try:
        # Parse URL để lấy cloud_name và public_id
        parsed = urlparse(player_url)
        params = parse_qs(parsed.query)
        
        cloud_name = params.get('cloud_name', [''])[0]
        public_id = unquote(params.get('public_id', [''])[0])
        
        print(f"  Cloud name: {cloud_name}")
        print(f"  Public ID: {public_id}")
        
        if not cloud_name or not public_id:
            return {
                "status": "error",
                "message": "Cannot extract cloud_name or public_id from URL"
            }
        
        # Tạo direct download URL
        direct_url = f"https://res.cloudinary.com/{cloud_name}/video/upload/{public_id}.mp4"
        print(f"  Direct URL: {direct_url}")
        
        # Tạo filename từ public_id
        filename = f"{public_id.replace('/', '_')}.mp4"
        file_path = os.path.join(volume_path, filename)
        
        # Check cache
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"File {filename} đã có trong cache")
            return {
                "status": "cached",
                "file": filename,
                "path": file_path,
                "size_mb": round(file_size / 1024 / 1024, 2),
                "direct_url": direct_url
            }
        
        # Download từ direct URL
        print(f"Đang tải {filename} từ Cloudinary...")
        response = requests.get(direct_url, stream=True, timeout=120)
        response.raise_for_status()
        
        # Get total size
        total_size = int(response.headers.get('content-length', 0))
        
        # Download với progress
        downloaded = 0
        with open(file_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                
                # Print progress every 1MB
                if total_size > 0 and downloaded % (1024 * 1024) < 8192:
                    progress = (downloaded / total_size) * 100
                    print(f"  Progress: {progress:.1f}% ({downloaded / 1024 / 1024:.1f} MB / {total_size / 1024 / 1024:.1f} MB)")
        
        file_size = os.path.getsize(file_path)
        print(f"[DONE] Tải xong {filename} ({file_size / 1024 / 1024:.2f} MB)")
        
        return {
            "status": "downloaded",
            "file": filename,
            "path": file_path,
            "size_mb": round(file_size / 1024 / 1024, 2),
            "direct_url": direct_url
        }
        
    except requests.exceptions.HTTPError as e:
        # Try webm format if mp4 fails
        if e.response.status_code == 404:
            print("  MP4 not found, trying webm format...")
            webm_url = direct_url.replace('.mp4', '.webm')
            
            try:
                response = requests.get(webm_url, stream=True, timeout=120)
                response.raise_for_status()
                
                filename = filename.replace('.mp4', '.webm')
                file_path = file_path.replace('.mp4', '.webm')
                
                with open(file_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                file_size = os.path.getsize(file_path)
                print(f"[DONE] Tải xong {filename} (WebM format, {file_size / 1024 / 1024:.2f} MB)")
                
                return {
                    "status": "downloaded",
                    "file": filename,
                    "path": file_path,
                    "size_mb": round(file_size / 1024 / 1024, 2),
                    "direct_url": webm_url
                }
            except:
                pass
        
        return {
            "status": "error",
            "message": f"HTTP Error {e.response.status_code}: {str(e)}",
            "tried_url": direct_url
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }