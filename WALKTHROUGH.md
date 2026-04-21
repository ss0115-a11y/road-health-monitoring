# Road Health Project - Complete Walkthrough Guide

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture & Tech Stack](#architecture--tech-stack)
3. [Getting Started](#getting-started)
4. [Detailed Component Guide](#detailed-component-guide)
5. [Running the Application](#running-the-application)
6. [Understanding the Workflow](#understanding-the-workflow)
7. [Troubleshooting](#troubleshooting)
8. [Advanced Usage](#advanced-usage)

---

## Project Overview

### What is Road Health?

**Road Health** is an intelligent road defect detection system that uses artificial intelligence (specifically YOLOv11 object detection) to automatically identify and map road damage from dashcam footage. 

**Primary Use Case:** Municipalities, road maintenance crews, and infrastructure agencies can use this system to:
- Automatically detect potholes and cracks in road surfaces
- Identify maintenance priorities based on defect severity
- Create geospatial maps of road damage
- Reduce manual road inspection time by 80%+

### Key Features

| Feature | Description |
|---------|-------------|
| 🎥 **Video Analysis** | Upload dashcam footage and get automatic defect detection |
| 🗺️ **GIS Mapping** | Visualize detected defects on interactive maps |
| 🤖 **AI Detection** | YOLOv11 model trained on 18,536+ annotated images |
| ⚡ **GPU Acceleration** | Real-time processing on NVIDIA GPU (RTX 3050+) |
| 📊 **Statistics** | Defect counting by category (Potholes, Cracks, etc.) |
| 🎛️ **Adjustable Confidence** | Fine-tune detection sensitivity (5% - 100%) |

---

## Architecture & Tech Stack

### System Architecture

```
Input Videos → Data Pipeline → YOLOv11 Model → Detection Output
                                     ↓
                          Streamlit Web Interface
                          (Video Analysis + Map View)
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **ML Model** | YOLOv11 (ultralytics) | Object detection engine |
| **Video Processing** | OpenCV (cv2) | Frame extraction & manipulation |
| **Web Framework** | Streamlit | Interactive user interface |
| **Mapping** | Folium + Streamlit-Folium | Geospatial visualization |
| **Data Handling** | Pandas | Statistics & data aggregation |
| **Hardware** | NVIDIA RTX 3050+ | GPU-boosted inference |
| **Dataset Provider** | Roboflow | Pothole detection dataset |

---

## Getting Started (Quick Start)

### Prerequisites
- Python 3.8+
- NVIDIA GPU (RTX 3050 or better; CPU mode available but slower)
- ~5 GB disk space for models and dataset

### Installation

```powershell
# 1. Create virtual environment
python -m venv road_health_env
road_health_env\Scripts\Activate.ps1

# 2. Install dependencies
pip install ultralytics opencv-python streamlit streamlit-folium pandas folium roboflow pyyaml

# 3. For GPU support (optional)
pip install torch torchvision torchaudio pytorch-cuda=11.8 -c pytorch -c nvidia

# 4. Launch application
streamlit run app.py
```

### Running the App

```powershell
# Activate environment
road_health_env\Scripts\Activate.ps1

# Start Streamlit
streamlit run app.py

# Open browser to: http://localhost:8501
```

---

## Detailed Component Guide

### 1. Core Scripts

#### **app.py** - Main Web Application
- **Purpose:** Interactive Streamlit dashboard for video analysis and mapping
- **Key Features:**
  - Video upload & processing
  - Real-time YOLO inference with adjustable confidence (5%-100%)
  - Defect categorization (Potholes, Cracks, Other)
  - Dual tabs: "Video Analysis" + "GIS Map View"
  - Live statistics (defect counts by type)

**Default Settings:**
```python
confidence = 0.15  # 15% confidence threshold (catches difficult damage)
model_path = 'runs/detect/road_health_new_dataset/weights/best.pt'
lat, lon = 19.2183, 72.9781  # Simulated GPS (Thane, Maharashtra)
```

#### **train.py** - Model Training
- **Purpose:** Train YOLOv11 model on your dataset
- **Configuration:**
  - 50 epochs training
  - Batch size: 4 (GPU-optimized)
  - Image size: 640x640
  - Early stopping: 15 epochs
  - GPU device: 0 (first GPU)

**Usage:**
```powershell
python train.py  # Takes 2-4 hours on RTX 3050
```

#### **test_yolo.py** - Model Testing
- **Purpose:** Quick validation of YOLO installation
- **What it does:** Runs inference on a sample bus image from Ultralytics

**Usage:**
```powershell
python test_yolo.py
```

### 2. Data Pipeline Scripts

#### **download_data.py** - Dataset Download
- Fetches 18,536 images from Roboflow (pothole detection dataset)
- Auto-extracts to train/valid/test folders
- Applies augmentation (rotation, brightness, noise)

```powershell
python download_data.py
```

#### **fix_labels.py** - Label Remapping
- Remaps class IDs to match YOLO format
- Example: Class 0 (Kaggle) → Class 3 (Your project)

#### **sanitize_dataset.py** - Data Cleaning
- Removes corrupt files (GIF misidentified as JPG)
- Fixes invalid class IDs (>3 → 3)
- Validates label integrity

```powershell
python sanitize_dataset.py
```

### 3. Configuration Files

#### **data.yaml** - Dataset Config
```yaml
path: C:/Road Health
train: train/images
val: valid/images
nc: 4
names:
  - 'Longitudinal Crack'
  - 'Transverse Crack'
  - 'Alligator Crack'
  - 'Pothole'
```

---

## Running the Application

### Step 1: Launch Streamlit
```powershell
streamlit run app.py
```

### Step 2: Open Web Browser
Visit: **http://localhost:8501**

### Step 3: Use Video Analysis Tab
1. Click "Upload Dashcam Video"
2. Select MP4, AVI, or MOV file
3. Adjust confidence slider (optional, default 15%)
4. View real-time detections with bounding boxes

### Step 4: Check GIS Map Tab
- View detected defects on interactive map
- Markers show detection locations (currently simulated as Thane)

---

## Understanding the Workflow

### Data Flow

```
Raw Video → Frame Extraction → YOLOv11 Inference
                                    ↓
                            Defect Detection
                                    ↓
                        Categorization (Severity)
                                    ↓
                    Mapping + Statistics Dashboard
```

### Detection Classes

| Class | ID | Severity | Action |
|-------|----|---------| --------|
| Pothole | 3 | **CRITICAL** | Repair ASAP |
| Alligator Crack | 2 | **HIGH** | Schedule repair |
| Longitudinal Crack | 0 | **MEDIUM** | Monitor |
| Transverse Crack | 1 | **MEDIUM** | Monitor |

### Confidence Threshold Guide

| Range | Sensitivity | Use Case |
|-------|------------|----------|
| 5%-15% | Very High | Find ALL damage |
| 15%-30% | High | Balanced (recommended) |
| 30%-60% | Medium | Reduce false positives |
| 60%-100% | Low | Only obvious damage |

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| **Model not found** | Run `python train.py` to train model |
| **Out of Memory** | Reduce batch size in train.py (batch=2) |
| **Video too slow** | Enable GPU: `python -c "import torch; print(torch.cuda.is_available())"` |
| **Streamlit won't start** | Run `pip install --upgrade streamlit` |
| **Port 8501 in use** | `streamlit run app.py --server.port 8502` |
| **Poor predictions** | Lower confidence threshold to 0.10 |

---

## Advanced Usage

### Custom Confidence Threshold
Edit app.py line 12:
```python
confidence = st.sidebar.slider("Model Confidence", 0.05, 1.0, 0.20)  # Changed default
```

### Add Real GPS Data
Replace simulated coordinates in app.py:
```python
# Instead of:
lat, lon = 19.2183, 72.9781

# Use actual GPS:
lat, lon = gps_data['latitude'], gps_data['longitude']
```

### Export Detection Results
Add to app.py:
```python
detections_df = pd.DataFrame(detections_map_data)
detections_df.to_csv("detections.csv", index=False)
```

### Use Different YOLO Version
In app.py or train.py:
```python
model = YOLO('yolov8m.pt')    # Medium (more accurate)
model = YOLO('yolo11l.pt')    # Large (best accuracy)
```

---

## Project Files Reference

```
Road Health/
├── app.py                 ← Main web application
├── train.py               ← Training script
├── test_yolo.py           ← Testing script
├── download_data.py       ← Dataset downloader
├── fix_labels.py          ← Label mapping
├── sanitize_dataset.py    ← Data cleaning
├── data.yaml              ← Dataset config
├── train/                 ← Training images & labels
├── valid/                 ← Validation images & labels
├── test/                  ← Test images & labels
├── runs/detect/          ← Training outputs
├── *.pt                   ← Model weights
└── WALKTHROUGH.md         ← This file
```

---

## Key Metrics

| Metric | Value |
|--------|-------|
| Dataset Size | 18,536 images |
| Training Time | ~2-4 hours (RTX 3050) |
| Model Size | ~100-150 MB |
| Inference Speed | 30-50 FPS (GPU), 5-10 FPS (CPU) |
| Detection Classes | 4 |
| Video Formats | MP4, AVI, MOV |

---

## Next Steps

- [ ] Database backend (PostgreSQL)
- [ ] REST API for integration
- [ ] Mobile app for field workers
- [ ] Email alerts for critical defects
- [ ] Historical trend analysis
- [ ] Multi-camera support

---

**Last Updated:** March 27, 2026  
**Version:** 1.0  
**Status:** Active Development

For YOLOv11 details: https://github.com/ultralytics/ultralytics
