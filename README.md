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
- **Languages:** C++ and Python
- **Hardware:** Yahboom robotic arm and a camera

## Recreate

```bash
git clone https://github.com/joebowen/Project-VERA.git
cd Project-VERA
```

### Play the AI virtually

No arm needed, just a C++ compiler such as `g++`.

```bash
g++ play.cpp board/board.cpp logic/logic.cpp -o checkers
./checkers
```

### Hook up the arm

1. Create the Python environment:
   ```bash
   conda create -n dofbot python=3.10
   conda activate dofbot
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
   pip install ultralytics pyserial opencv-python numpy
   ```
2. Plug the arm in over USB and power it on.
3. Find its port:
   ```bash
   python -m serial.tools.list_ports -v
   ```
4. Get Yahboom's `Arm_Lib` driver from their [download center](https://www.yahboom.net/download). It isn't included in this repo.

