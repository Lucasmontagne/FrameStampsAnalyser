import cv2
import json
import numpy as np

""" 
As an input : 
- The video with X frames
- The timestamps for each frame
- Some wifi timestamps that are close to the video timestamps

This should display the video and allow to navigate +1/-1 frame
and highlight the frame close to a wifi timestamp

"""

# All the paths
video_path = "C:\\Users\\lmontagne\\Downloads\\video.mov"
frames_path = "C:\\Users\\lmontagne\\Downloads\\timestamps.json"
packet_path = "C:\\Users\\lmontagne\\Downloads\\packets.json"

# Handle video Json part
# Load timestamps
with open(frames_path, "r") as f:
    data = json.load(f)
frame_times = data["frameTimes"]
start_time = frame_times[0]

# Load wifi
with open(packet_path, "r") as f:
    data = json.load(f)
packet_times = data["frameTimes"]

# Transform and compare (True for closest frames)
times_f = np.array(frame_times)
times_p = np.array(packet_times)
selected_frames = np.zeros(len(times_f), dtype=bool)
print(len(selected_frames))
for p in times_p:
    idx = np.abs(times_f - p).argmin()
    selected_frames[idx] = True

# Load video
cap = cv2.VideoCapture(video_path)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(total_frames)
fps = cap.get(cv2.CAP_PROP_FPS)
window = "Video"
cv2.namedWindow(window)
current_frame = 0


def on_trackbar(val):
    global current_frame
    current_frame = val


def draw_timeline(frame, selected_frames, current_frame):
    h, w = frame.shape[:2]

    timeline_height = 20
    timeline = np.zeros((timeline_height, w, 3), dtype=np.uint8)

    n = len(selected_frames)

    for i in range(n):
        x1 = int(i * w / n)
        x2 = int((i + 1) * w / n)

        if selected_frames[i]:
            timeline[:, x1:x2] = (0, 200, 0)  # vert
        else:
            timeline[:, x1:x2] = (60, 60, 60)  # gris

    # curseur actuel
    x = int(current_frame * w / n)
    cv2.line(timeline, (x, 0), (x, timeline_height), (0, 0, 255), 2)

    # concaténer sous l'image
    combined = np.vstack([frame, timeline])
    return combined


cv2.createTrackbar("Frame", window, 0, total_frames - 1, on_trackbar)

while True:
    cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
    ret, frame = cap.read()

    if not ret:
        break

    # CAluclations for texts
    time_sec = current_frame / fps

    timestamp = 0
    if current_frame < len(frame_times):
        timestamp = frame_times[current_frame]

    is_close_to_wifi = selected_frames[current_frame]

    # Display info for frame indexes
    text = f"Frame: {current_frame}/{total_frames}  Time: {time_sec:.3f}s"
    cv2.putText(frame, text, (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Display info for acqui timestamps
    text2 = f"Timestamp: {timestamp}"
    cv2.putText(frame, text2, (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    if is_close_to_wifi:
        cv2.putText(frame, "WIFI SIGNAL DETECTED", (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Show image
    frame = draw_timeline(frame, selected_frames, current_frame)
    cv2.imshow(window, frame)
    cv2.setTrackbarPos("Frame", window, current_frame)

    key = cv2.waitKey(30) & 0xFF

    if key == ord('q'):
        break
    elif key == ord('d'):  # next frame
        current_frame = min(current_frame + 1, total_frames - 1)
    elif key == ord('a'):  # previous frame
        current_frame = max(current_frame - 1, 0)

cap.release()
cv2.destroyAllWindows()
