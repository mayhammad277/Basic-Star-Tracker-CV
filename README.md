# Basic-Star-Tracker-CV
A lightweight, OpenCV-based star tracking and debris detection system. Features fuzzy-logic LPF preprocessing, template matching for orientation, and Pi-to-STM32 serial telemetry.

# 🛰️ Basic Star Tracker (CV Edition)

A robust, traditional computer vision pipeline for satellite orientation and debris tracking. This repository uses geometric optics and template matching rather than heavy deep learning, making it ideal for edge deployment on microcontrollers and SBCs.

---

## 🛠️ Core Methodology
This version of the star tracker operates on three main pillars:
1. **Preprocessing:** Uses Fuzzy Low-Pass Filtering to isolate star centroids from sensor noise.
2. **Orientation:** Employs `cv2.matchTemplate` against a pre-generated library of reference celestial patches.
3. **Telemetry:** Communicates via UART (`serial`) to flight controllers (STM32).

---

## 📂 Project Structure

| File | Description |
| :--- | :--- |
| `final_final_star_command_main.py` | The master control loop integrating tracking and telemetry. |
| `final_final_track_get_angle.py` | Handles focal length calibration and distance finding logic. |
| `final_final_star_track_noftt_lpf.py` | Pre-processing engine featuring the Fuzzy LPF and morphology filters. |
| `compare_devide.py` | Image comparison utility using `TM_CCOEFF_NORMED` for template matching. |
| `final_pi_stm.py` | The hardware interface layer for Serial/UART communication. |
| `get_img.py` / `img.py` | Utilities for manual calibration and capturing reference star maps. |

---

## 🚀 Setup & Usage

### **1. Calibration**
First, determine your camera's focal length by capturing an object at a known distance:
```bash
python final_final_track_get_angle.py


```


### **2. Hardware Integration**
If deploying on a Raspberry Pi to talk to an STM32, ensure your serial ports are configured (/dev/serial0):
```bash
python final_pi_stm.py

```

### **3. Running the Tracker**
To start the live tracking and distance estimation feed:

```bash
python final_final_star_command_nofft_lpf_temp_match_main.py
```
📐 Mathematical Foundation :

Distance Finding

The system uses the Triangle Similarity principle to estimate distance to detected objects (debris or known star patterns)
:$$D = \frac{W \times F}{P}$$$D$: 
- Estimated Distance$W$: Known Width of the object
- $F$: Focal Length of the camera
- $P$:Perceived width in pixels.



Fuzzy Low-Pass Filter:

To handle "dim" or "noisy" environments, we apply a morphological close followed by a custom fuzzy LPF to ensure only high-confidence star centroids are passed to the matcher.





Visualisations :


<img width="1920" height="1080" alt="fs3" src="https://github.com/user-attachments/assets/3d0968a0-824e-441e-89f0-feede8401dc9" />







<img width="1920" height="1080" alt="fs2" src="https://github.com/user-attachments/assets/9e4493e4-839c-49bc-8e0b-c1ecc2ec43ed" />





<img width="1920" height="1080" alt="fs5" src="https://github.com/user-attachments/assets/c615357b-770e-42a7-8a44-85d822592ab7" />














📜 License
MIT License.


---







### **4. Key Differences from the Transformer Version**

* **Logic:** This version is **deterministic**. It compares the current frame to reference images using pixel-wise correlation rather than learned embeddings.
* **Hardware:** Runs significantly faster on CPUs without needing a GPU.
* **Precision:** Highly dependent on the quality of your `rf3.png` (reference) images and your `Focal_length_found` calibration.

This "Basic" repo is essentially your **flight-ready lightweight core**, whereas the Stellar Transformer repo is your **high-accuracy heavy lifter**.
