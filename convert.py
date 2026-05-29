import os
import cv2
import pandas as pd

# Set your folders
VIDEO_FOLDER = r"C:\Users\User\OneDrive\Desktop\RApha\physio exc"
OUTPUT_CSV = "video_inventory.csv"

video_extensions = ('.mp4', '.avi', '.mov', '.mkv')
data = []

for root, dirs, files in os.walk(VIDEO_FOLDER):
    for file in files:
        if file.lower().endswith(video_extensions):
            path = os.path.join(root, file)
            size_mb = round(os.path.getsize(path) / (1024 * 1024), 2)
            
            # Read video internal details
            cap = cv2.VideoCapture(path)
            if cap.isOpened():
                fps = cap.get(cv2.CAP_PROP_FPS)
                frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                duration = round(frames / fps, 2) if fps > 0 else 0
                cap.release()
            else:
                fps, duration, w, h = "N/A", "N/A", "N/A", "N/A"
                
            data.append({
                "File Name": file,
                "Duration (sec)": duration,
                "Resolution": f"{w}x{h}" if isinstance(w, int) else "N/A",
                "FPS": fps,
                "Size (MB)": size_mb,
                "Full Path": path
            })

pd.DataFrame(data).to_csv(OUTPUT_CSV, index=False)
print(f"CSV created successfully: {OUTPUT_CSV}")
