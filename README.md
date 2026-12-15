# Project VERA
*Very Educated Robotic Arm*

Project VERA enables a Yahboom robotic arm to play checkers against a human opponent by combining search algorithms, computer vision, and robotics into one system.

## How It Works

1. **See:** A camera reads the state of the board.
2. **Think:** A game AI decides on the best move.
3. **Move:** The robotic arm physically carries it out.

## Tech Stack

- **Game AI:** Minimax with alpha-beta pruning
- **Computer vision:** YOLO26n-seg, developed on Roboflow
- **Language:** Python
- **Hardware:** Yahboom robotic arm and a camera

## Recreate

```bash
git clone https://github.com/joebowen/Project-VERA.git
cd Project-VERA
```

### Play the AI virtually

No arm needed, just Python.

```bash
python play.py
```

### Hook up the arm

1. Create the Python environment:
   ```bash
   conda create -n dofbot python=3.10
   conda activate dofbot
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   pip install ultralytics pyserial opencv-python numpy
   ```
2. Plug the arm in over USB (micro USB on the expansion board) **and** connect its 12V supply and switch it on. USB alone won't power the servos.
3. Find its port (a CH340 USB-SERIAL device, `COM4` on the dev machine):
   ```bash
   python -m serial.tools.list_ports -v
   ```
4. Install Yahboom's serial `Arm_Lib` driver. It isn't on pip or in this repo. From the **Communication Protocol-Python Library** folder linked on [yahboom.net/study/DOFBOT_SE](https://www.yahboom.net/study/DOFBOT_SE), download `1.Install Python module/0.py_install.zip`, unzip it, then:
   ```bash
   cd 0.py_install
   pip install .
   ```
5. Move a servo to check it works (angles 0-180, servo 5 is 0-270):
   ```python
   from Arm_Lib import Arm_Device

   arm = Arm_Device(com="COM4")                # use your port from step 3
   arm.Arm_serial_servo_write(1, 90, 1000)     # servo id 1-6, angle, time in ms
   ```

> **Note:** `Arm_serial_servo_read` is unreliable on Windows (it returns wrong or `None` values), so track the angles you command in code rather than reading them back.

