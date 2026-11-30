<h1 align="center">FlexiTac</h1>

<p align="center">
  <b>An Open-Source, Scalable Tactile Solution for Robotic Systems</b><br>
  <sub>Binghao Huang, Yunzhu Li · Columbia University</sub>
</p>

<p align="center">
  <a href="https://flexitac.github.io/"><b>Website</b></a> ·
  <a href="https://flexitac.github.io/doc/"><b>Docs</b></a> ·
  <a href="https://flexitac.github.io/doc/get-started/"><b>Quickstart</b></a> ·
  <a href="https://flexitac.github.io/flexitac-gen/"><b>FlexiTac-Gen</b></a> ·
  <a href="https://arxiv.org/abs/2604.28156"><b>Paper</b></a>
</p>

![A FlexiTac setup: (a) the sensor on a UMI soft gripper finger, its two tails in FFC extenders and two flat cables to the 32 × 16 reading board with an Arduino Nano; (b) the sensor pad from above, with its 24 × 64 mm sensing area, gold fingers and stiffeners](image.png)

## What's in this repo

| Path | What it is |
|---|---|
| [`32_16_fast.ino`](32_16_fast.ino) | Arduino firmware for the reading board: scans the sensor and streams 16 × 32 frames over serial |
| [`fast_32_16.py`](fast_32_16.py) | Python live heatmap of that stream |
| [`flexitac-gen/`](flexitac-gen/) | Source of [FlexiTac-Gen](https://flexitac.github.io/flexitac-gen/), which designs a sensor's two FPCs for your own gripper, in the browser |

To read a sensor without cloning this repo, `pip install flexitac` ([Option 1](#option-1-quick-start) below). To build one, follow the [docs](https://flexitac.github.io/doc/get-started/) or the original [Hardware Assembly Tutorial](https://docs.google.com/document/d/1bvz6AL7BUkhj4Dj7n9DFXTjnGIX4-ziN8-smiCKpVZU/edit?usp=sharing).

## Hardware Description

A FlexiTac sensor is scanned row-by-row and column-by-column by the microcontroller, then streamed to the host computer over serial.

In the current fast example:

- tactile resolution: **16 × 32**
- serial baud rate: **2,000,000**
- frame format: **2-byte header + 512 data bytes**
- frame header: `0xAA 0x55`
- data type: **8-bit unsigned values**

The provided Python script initializes a baseline from the first few frames, subtracts the baseline, applies thresholding and normalization, and displays the tactile response as a heatmap.



## Option 1 (Quick Start) 

The fastest way to get running is to install the official [`flexitac`](https://pypi.org/project/flexitac/) package from PyPI. It bundles the firmware flasher, serial reader, and live heatmap as CLI tools — no need to clone this repo.


### 1. Upload the Arduino firmware

Open `32_16_fast.ino` in the Arduino IDE, select the correct board and serial port, and upload it to the microcontroller.

After uploading, the board should appear as a serial device such as:

```bash
/dev/ttyUSB0
```

### 2. Install

```bash
pip install "flexitac[examples]"
```

The `[examples]` extra pulls in `matplotlib` for the live heatmap.

### 3. Stream / visualize

```bash
sudo chmod 777 /dev/ttyUSB*
flexitac-heatmap --port /dev/ttyUSB0      # live heatmap
flexitac-stream  --port /dev/ttyUSB0      # raw stream + FPS/stats
```

### 4. Use from Python

```python
from flexitac import FlexiTacSensor

with FlexiTacSensor("/dev/ttyUSB0") as sensor:
    for frame in sensor:
        print(frame.normalized.shape, frame.normalized.max())
```

Source and issue tracker for the Python package: https://github.com/WT-MM/PyFlexiTac

---

## Option 2 (Development Installation)

Use this path if you want to modify the firmware, hack on the visualization script, or develop against the raw hardware protocol. This is the source that the PyPI package wraps.

### 1. Upload the Arduino firmware

Open `32_16_fast.ino` in the Arduino IDE, select the correct board and serial port, and upload it to the microcontroller.

After uploading, the board should appear as a serial device such as:

```bash
/dev/ttyUSB0
```


### 2. Install Python dependencies

Install the required Python packages:

```bash
pip install numpy pyserial opencv-python scipy
```

### 3. Check the serial port

Verify the device path on your machine:

```bash
ls /dev/ttyUSB*
```


If needed, update the port in the Python script:

```python
PORT = "/dev/ttyUSB0"
```

### 4. Linux serial permission if needed

If you do not have permission to access the serial device, run:

```bash
sudo chmod 777 /dev/ttyUSB*
```

### 5. Run the example

Start the Python visualizer with:

```bash
python3 fast_32_16.py
```

## 🏷️ License
FlexiTac © 2026 by Columbia University is licensed under CC BY-NC 4.0. To view a copy of this license, visit https://creativecommons.org/licenses/by-nc/4.0/


##  Acknowledgment
We thank Yiyue Luo, Devin Murphy, Michael Foshey, Xinyue Zhu, Yunxi Zhu, Naian Tao, Wesley Maa, Jimmy Wang, Binglin Wang, Irving Fang, Hongyu Li, Yixuan Wang, Hanxiao Jiang, Kaifeng Zhang, Changyi Lin, Xuhui Kang, Yuhao Zhou, Pokuang Zhou, Siyu Ma, Chang Yu, Yuqi Liang, Haonan Chen, Rao Fu, Jinzhou Li, Yuming Gu, Fan Cheng, Xinyi Yang, Mingtong Zhang, Baoyu Li, Toru Lin, Haozhi Qi, Iretiayo Akinola
, Jie Xu, and Yu-Wei Chao for their valuable discussions and support.