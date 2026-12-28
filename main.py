import time
from datetime import datetime
from pathlib import Path

import cv2
import mss
import numpy as np


def create_session(folder_name):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    session_folder = Path(folder_name) / f"session_{timestamp}"

    session_folder.mkdir(parents=True, exist_ok=True)

    return session_folder


def capture_screenshots(count, interval):
    session_folder = create_session("screenshots")

    with mss.MSS() as sct:
        monitor = sct.monitors[1]

        width = monitor["width"]
        height = monitor["height"]

        print(f"Screen Resolution: {width}x{height}")

        for i in range(count):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

            file_path = session_folder / f"screenshot_{timestamp}.png"

            sct.shot(mon=1, output=str(file_path))

            print(f"Screenshot {i + 1} saved to {file_path}")

            if i < count - 1:
                time.sleep(interval)

    print("Screenshot session completed.")


def record_screen(duration=10, fps=20):
    session_folder = create_session("recordings")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    video_path = session_folder / f"recording_{timestamp}.mp4"

    with mss.MSS() as sct:
        monitor = sct.monitors[1]

        first_frame = np.array(sct.grab(monitor))
        first_frame = cv2.cvtColor(first_frame, cv2.COLOR_BGRA2BGR)

        height, width = first_frame.shape[:2]

        codec = cv2.VideoWriter_fourcc(*"mp4v")

        video = cv2.VideoWriter(
            str(video_path),
            codec,
            fps,
            (width, height)
        )

        if not video.isOpened():
            video.release()
            raise RuntimeError("Unable to initialize video writer.")

        print(f"Recording Resolution: {width}x{height}")
        print(f"Target FPS: {fps}")
        print(f"Duration: {duration} seconds")
        print("Recording started...")
        print("Press Ctrl+C to stop early.")

        start_time = time.perf_counter()
        frame_count = 0
        total_frames = int(duration * fps)

        try:
            while frame_count < total_frames:
                frame_time = start_time + frame_count / fps

                delay = frame_time - time.perf_counter()

                if delay > 0:
                    time.sleep(delay)

                if frame_count == 0:
                    frame = first_frame
                else:
                    screenshot = sct.grab(monitor)

                    frame = np.array(screenshot)

                    frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGRA2BGR
                    )

                elapsed = time.perf_counter() - start_time

                target_frame = min(
                    int(elapsed * fps) + 1,
                    total_frames
                )

                while frame_count < target_frame:
                    video.write(frame)
                    frame_count += 1

        except KeyboardInterrupt:
            print("\nRecording stopped manually.")

        finally:
            video.release()

        print("Recording completed.")
        print(f"Total frames written: {frame_count}")
        print(f"Video saved to: {video_path}")


def main():
    print("\n========== CaptureIQ ==========")
    print("1. Capture Screenshots")
    print("2. Record Screen")
    print("3. Exit")

    choice = input("\nEnter your choice: ").strip()

    try:
        if choice == "1":
            count = int(input("Number of screenshots: "))
            interval = float(input("Interval in seconds: "))

            if count <= 0 or not (0 <= interval < float("inf")):
                print("Enter a positive count and a valid interval.")
                return

            capture_screenshots(count, interval)

        elif choice == "2":
            duration = int(input("Recording duration in seconds: "))
            fps = int(input("Enter FPS (recommended 20): "))

            if duration <= 0 or not 1 <= fps <= 60:
                print("Enter a positive duration and FPS between 1 and 60.")
                return

            record_screen(duration, fps)

        elif choice == "3":
            print("Exiting CaptureIQ.")

        else:
            print("Invalid choice.")

    except ValueError:
        print("Please enter valid numeric values.")

    except (OSError, RuntimeError, cv2.error) as error:
        print(f"Error: {error}")

    except KeyboardInterrupt:
        print("\nOperation cancelled.")


if __name__ == "__main__":
    main()