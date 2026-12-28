import mss
import time
from datetime import datetime

with mss.MSS() as sct:
    monitor = sct.monitors[1]

    width = monitor['width']
    height = monitor['height']

    print(f"Screen Resolution: {width}x{height}")

    for i in range(5):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        screenshot = sct.shot(
            mon=1,
            output=f"screenshots/screenshot_{timestamp}.png"
        )
        
        print(f"Screenshot {i+1} saved to {screenshot}")
        time.sleep(2)

