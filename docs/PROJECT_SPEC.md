# SagarWatch-SAR: A-to-Z Project Specification & Engineering Blueprint

**Subtitle:** Multi-Sensor Maritime Dark Vessel Detection, Spatiotemporal AIS Fusion & Evidence-Trace Alerting for the Indian Ocean Region (IOR)\
**Domain:** Defence / Maritime Domain Awareness (MDA) | Synthetic-Aperture Radar (SAR) | Deep Learning & Geospatial AI\
**Strategic Alignment:** Indian Navy / Indian Coast Guard | iDEX Open Challenges | DRDO / ISRO Open Data Ecosystem\
**Document Version:** 1.0\
**Target Tier:** Strong Engineering Portfolio / Research-Ready Prototype (TRL 1–3 $\rightarrow$ TRL 4 Software Pipeline)

---

## 1. Executive Summary

**SagarWatch-SAR** is an end-to-end Maritime Domain Awareness (MDA) system that detects non-cooperative ("dark") vessels operating without Automatic Identification System (AIS) broadcasts across the Indian Ocean Region—under cloud cover, monsoon weather, and darkness—using open **Synthetic-Aperture Radar (SAR)** satellite imagery.

Unlike tutorial-grade object detection demos that simply draw bounding boxes on pre-cropped ship datasets, SagarWatch-SAR implements the complete operational intelligence chain:

1. **Memory-safe geospatial tiling** of full-swath SAR GeoTIFF scenes (`rasterio` windowed reads).
2. **Domain-specific radar preprocessing** (decibel $\sigma^0$ calibration, Lee speckle filtering, coastline buffering, and fixed offshore infrastructure masking).
3. **Rigorous classical-vs-deep-learning benchmarking** (2D CA-CFAR baseline vs. multi-channel `YOLO11m` / `RT-DETR` with sliced inference).
4. **Physics-aware spatiotemporal AIS fusion** accounting for dead-reckoning kinematics and SAR azimuth displacement.
5. **Calibrated Evidence-Trace alerting** that separates probable dark vessels from compliant ships, fixed oil rigs, and low-confidence sea clutter.
6. **Cross-sensor operational transfer** from Sentinel-1 / xView3-SAR onto **ISRO EOS-04 (RISAT-1A)** and **NISAR S-SAR** scenes over Indian coastal waters (Visakhapatnam, Mumbai / Mumbai High, Kochi, Port Blair).

---

## 2. Operational Context & Indian Defence Alignment

### 2.1 The Real Capability Gap

Optical satellites fail during the Southwest/Northeast Monsoons and at night. The Indian Navy and Coast Guard monitor millions of square kilometers across the Arabian Sea, Bay of Bengal, and Andaman & Nicobar choke points for:

* **Illegal, Unreported, and Unregulated (IUU) fishing**
* **Smuggling, piracy, and unauthorized transshipment**
* **Unflagged or AIS-spoofing ("dark") commercial and tactical vessels**

### 2.2 Ecosystem Alignment (Open to Individuals)

* **iDEX (Innovations for Defence Excellence):** Aligns with maritime surveillance and AI-driven sensor-fusion problem statements. No minimum TRL is required to apply; a validated bench/software proof-of-concept (TRL 1–3) qualifies prior to SPARK grant incorporation (up to ₹1.5 crore).
* **ISRO Open Data Mandate:** Uses free **Bhoonidhi Portal** (`bhoonidhi.nrsc.gov.in`) SAR products (**EOS-04 C-band** and **NISAR S-band**), demonstrating indigenous sensor compatibility.
* **Non-Hardware / Compute-Honest Rationale:** Unlike UAV Edge-ISR (which requires strict SWaP deployment on Jetson/Hailo), SAR maritime scenes are massive GeoTIFF swaths processed at **ground stations or cloud nodes**. Therefore, Phase 1–2 deployment targets a **containerized FastAPI + ONNX Runtime ground-station service**, not a microcontroller.

### 2.3 Honest Operational Scope Boundaries

* **EOS-04 Free Modes (`MRS` / `CRS`) Resolution:** Free open-data modes offer \~25–33 m azimuth resolution (`MRS`, 160 km swath) and \~50 m azimuth resolution (`CRS`, 220–240 km swath) with \~50 m geolocation accuracy.
* **Minimum Detectable Vessel Class:** Scoped explicitly to **medium-to-large commercial and industrial vessels ($\ge 50\text{–}80\text{ m}$ length)** on free ScanSAR products. Sub-pixel wooden boats are explicitly declared out-of-scope for medium-resolution SAR.
* **Historical vs. Live AIS:** Public free real-time AIS around India is restricted. Validation uses **historical archived scenes paired with Global Fishing Watch (GFW) API v3 snapshots** (non-commercial, CC BY-NC 4.0) rather than claiming a free live naval AIS feed.

---

## 3. System Architecture

The system operates as a decoupled three-stage pipeline connected by strict `Pydantic` data contracts (`shared/schemas.py`):

```text
[Raw SAR GeoTIFF: Sentinel-1 / ISRO EOS-04 / NISAR L2-GCOV]
                            │
                            ▼
┌──────────────────────────────────────────────────────────┐
│ STAGE 1: Geospatial Tiling & Clutter Suppression         │
│  • Windowed rasterio reads (800×800 px, 128 px overlap)  │
│  • Linear-to-dB scaling & outlier clipping [-25, +5 dB]  │
│  • Lee speckle filtering + local contrast channel        │
│  • Buffered coastline mask (+200 m inland / -50 m sea)   │
└───────────────────────────┬──────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌───────────────────────────┐ ┌────────────────────────────┐
│ STAGE 2A: Classical Base  │ │ STAGE 2B: Deep Learning    │
│  • 2D CA-CFAR detector    │ │  • YOLO11m / RT-DETR       │
│  • Guard & background win │ │  • SAHI sliced inference   │
│  • Local SNR (dB) output  │ │  • ONNX FP16/INT8 export   │
└─────────────┬─────────────┘ └─────────────┬──────────────┘
              └─────────────┬───────────────┘
                            │  Merge NMS + Affine Transform
                            │  Pixel (row, col) ──► WGS84 (lat, lon)
                            ▼
┌──────────────────────────────────────────────────────────┐
│ STAGE 3: Physics-Aware AIS Fusion & Evidence-Trace       │
│  • GFW API v3 historical AIS & fixed infrastructure      │
│  • Dead-reckoning projection (SOG/COG to SAR timestamp)  │
│  • SAR azimuth-shift uncertainty compensation            │
│  • cKDTree spatial matching & 4-tier Evidence-Trace      │
└───────────────────────────┬──────────────────────────────┘
                            │
                            ▼
┌──────────────────────────────────────────────────────────┐
│ SERVING & TACTICAL UI                                    │
│  • FastAPI REST service (Dockerized)                     │
│  • GeoJSON tactical report export                        │
│  • Interactive Leaflet/Folium map viewer                 │
└──────────────────────────────────────────────────────────┘
```

### 3.1 Four-Tier Evidence-Trace Output Classification

Rather than emitting black-box binary alarms, every detected target is classified with structured diagnostic reasons:

| Alert Class | Color | Decision Criteria | Operational Action |
| :--- | :--- | :--- | :--- |
| `COMPLIANT_MATCHED` | Green | Matched to an AIS ping within kinematic + azimuth uncertainty window | Log MMSI, track history, length consistency |
| `PROBABLE_DARK_VESSEL` | Red | High DL confidence, CFAR-corroborated, $>500\text{ m}$ from known fixed rig/pier, no AIS match | Priority analyst alert with coordinates & SNR |
| `FIXED_INFRASTRUCTURE` | Slate/Grey | Overlaps GFW fixed infrastructure layer or persistent scatterer mask | Suppress from dark-vessel alerts (audit log) |
| `AMBIGUOUS_CLUTTER` | Amber | Low DL confidence, uncorroborated by CFAR, or $<2\text{ km}$ inshore in high sea clutter | Route to human-in-the-loop review queue |

---

## 4. Mathematical & Physics Foundations

Raw linear SAR intensity spans several orders of magnitude. To stabilize neural network gradients and suppress bright land spikes:

$$
\sigma^0_{\text{dB}} = 10 \cdot \log_{10}(\max(I, \epsilon))
$$

Values are clipped to $[\sigma_{\min}, \sigma_{\max}]$ (default $[-25.0, +5.0]\text{ dB}$) and scaled to $[0, 255]$ (`uint8`) for vision backbones:

$$
I_{\text{norm}} = \text{clip}\left(\frac{\sigma^0_{\text{dB}} - \sigma_{\min}}{\sigma_{\max} - \sigma_{\min}}, 0, 1\right) \times 255
$$

### 4.2 3-Channel SAR Input Representation

Because SAR is single- or dual-polarization rather than RGB, inputs are constructed as physics-informed 3-channel tensors:

* **Dual-Pol Sensors (`Sentinel-1 VV/VH` or `EOS-04 HH/HV`):** `[Co-Pol dB, Cross-Pol dB, (Co-Pol - Cross-Pol) dB]`
* **Single-Pol Fallback (e.g., `LS-SSDD-v1.0`):** `[Raw Intensity dB, Lee-Filtered dB, Local Contrast Map]`

### 4.3 2D CA-CFAR Thresholding (Classical Baseline)

For each pixel under test with linear power $I$, let $\mu_{\text{bg}}$ be the mean power in an outer background ring excluding an inner guard window. The local Signal-to-Noise Ratio is:

$$
\text{SNR}_{\text{dB}} = 10 \cdot \log_{10}\left(\frac{I}{\mu_{\text{bg}}}\right)
$$

A target hit is triggered when $\text{SNR}_{\text{dB}} \ge \alpha_{\text{dB}}$ (typically swept across $10\text{–}16\text{ dB}$ to trace the Receiver Operating Characteristic / False-Alarm curve).

### 4.4 SAR Azimuth Displacement (Moving Ship Offset)

A vessel moving with a radial velocity component $v_r$ toward or away from the radar line-of-sight undergoes a Doppler frequency shift, displacing its imaged position **along the satellite's azimuth (flight) track** by:

$$
\Delta x_{\text{az}} \approx \frac{R \cdot v_r}{V_{\text{sat}}}
$$

where $R$ is the slant range to the target ($\sim 600\text{–}900\text{ km}$) and $V_{\text{sat}}$ is the satellite ground velocity ($\sim 7.5\text{ km/s}$). A vessel moving at $10\text{ knots}$ ($\sim 5.1\text{ m/s}$) can appear hundreds of meters displaced from its wake or AIS position. Our matching engine widens its elliptical uncertainty radius along the orbit azimuth vector instead of using a naive isotropic circle.

---

## 5. Multi-Tier Dataset Strategy

To avoid exhausting Google Drive and Colab storage (the full `xView3-SAR` dataset exceeds **1.4 TB**), SagarWatch-SAR uses a **3-tier dataset stack**:

| Tier | Dataset | Approx. Size | Sensor / Band | Purpose & Split Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | **LS-SSDD-v1.0** (`radars.ac.cn` / GitHub) | \~2.5 GB | Sentinel-1 (C-band), 9,000 chips (`800×800 px`) | Fast Colab iteration; heavy inshore/port clutter. Official split: scenes `01–10` train, `11–15` test (zero scene leakage). |
| **Tier 2** | **xView3-SAR Subset** (`iuu.xview.us`) | \~35–45 GB (15–20 coastal scenes) | Sentinel-1 dual-pol (`VV`/`VH`) | Multi-polarization training, vessel vs. fixed structure classification, and vessel length estimation. |
| **Tier 3** | **ISRO Bhoonidhi** (`bhoonidhi.nrsc.gov.in`) | \~1–3 GB / scene | **EOS-04 MRS/CRS** (`HH+HV`, C-band) & **NISAR S-SAR** (`L2-GCOV`, S-band) | Unseen cross-sensor operational test over Indian ports (Visakhapatnam, Mumbai/Mumbai High, Kochi, Port Blair). |

### 5.1 External Verification Layers (Global Fishing Watch API v3)

* **Fixed Infrastructure Layer:** Known oil rigs, platforms, and offshore wind/buoy structures (crucial for Mumbai High and KG Basin hard-negative suppression).
* **Historical Sentinel-1 SAR Detections & AIS Gap Events:** Used to cross-validate dark-vessel flags on archived dates.
* **Attribution Requirement:** All UI maps and reports must display `"Powered by Global Fishing Watch."` (CC BY-NC 4.0).

---

## 6. Repository Structure

```text
sagarwatch-sar/
├── configs/
│   ├── sensor_profiles.yaml       # Sentinel-1, EOS-04 MRS/CRS, NISAR S-SAR metadata
│   └── thresholds.yaml            # dB clipping, CFAR alpha_dB, AIS match radii
├── data/                          # Git-ignored (keep large GeoTIFFs out of Git)
│   ├── raw/                       # bhoonidhi/ | xview3_subset/ | ls_ssdd/ | gfw/
│   ├── tiles/                     # 800x800 normalized chips + manifest JSONs
│   └── manifests/                 # scene_registry.csv & strict scene-level splits
├── shared/
│   └── schemas.py                 # Pydantic contracts (SarSceneMeta, RawDetection, EvidenceTrace)
├── sar_core/
│   ├── tiler.py                   # Memory-safe rasterio windowed GeoTIFF tiler
│   ├── filters.py                 # Lee speckle filter + buffered coastline land mask
│   ├── cfar_baseline.py           # Classical 2D CA-CFAR detector benchmark
│   └── geometry.py                # Pixel <-> WGS84 affine transforms & azimuth-shift math
├── models/
│   ├── train_colab.ipynb          # Colab GPU training (LS-SSDD baseline & xView3 fine-tune)
│   ├── infer_sahi.py              # Full-scene sliced inference + merge NMS -> GeoJSON
│   └── export_onnx.py             # FP16/INT8 ONNX export + latency profiler
├── fusion/
│   ├── gfw_client.py              # Async Global Fishing Watch API v3 fetcher
│   └── matcher.py                 # Dead-reckoning cKDTree + Evidence-Trace classifier
├── app/
│   ├── api.py                     # FastAPI REST service
│   └── static/map_viewer.html     # Interactive Leaflet map viewer
├── notebooks/
│   ├── 01_data_audit_bhoonidhi.ipynb
│   ├── 02_cfar_vs_dl_ablation.ipynb
│   └── 03_eos04_nisar_transfer.ipynb
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## 7. Technology Stack & Compute Split

| Layer | Technologies | Where It Runs |
| :--- | :--- | :--- |
| **Geospatial & SAR Core** | `rasterio`, `geopandas`, `shapely`, `scipy`, `scikit-image`, `numpy` | Local PC (Windows / Python 3.12 venv) |
| **Deep Learning Training** | `PyTorch`, `Ultralytics YOLO11m` / `RT-DETR`, `SAHI` | Google Colab (T4 / L4 / A100 GPU) |
| **Fusion & Verification** | `gfw-api-python-client`, `scipy.spatial.cKDTree`, `pydantic` | Local PC / Server |
| **Inference Runtime** | `ONNX Runtime` (FP16 / INT8 quantization) | Local PC / Docker Container |
| **API & Visualization** | `FastAPI`, `uvicorn`, `Leaflet` / `Folium` (GeoJSON) | Local PC / Docker Container |

---

## 8. Evaluation Framework & Ablation Plan

Defence evaluators reject single headline metrics (`mAP = 0.94`). SagarWatch-SAR reports four structured evaluation tables:

1. **Spatial Zone Breakdown:** Separate metrics for **Inshore ($<2\text{ km}$ from coast)** vs. **Open Ocean ($>2\text{ km}$)**, tracking:
   * Precision, Recall, $F_1$ Score
   * **False Alarms per $100\text{ km}^2$** (primary operational metric)
2. **Classical vs. Deep Learning Ablation:**
   * `CA-CFAR (raw)` $\rightarrow$ `CA-CFAR (+ land mask)` $\rightarrow$ `YOLO11m (raw)` $\rightarrow$ `YOLO11m (+ Lee filter + land mask)`
3. **Vessel-Length Sensitivity:** Recall bucketed by estimated vessel length ($<50\text{ m}$, $50\text{–}100\text{ m}$, $100\text{–}200\text{ m}$, $>200\text{ m}$) to document the physical resolution limit of `MRS`/`CRS` swaths.
4. **Cross-Sensor & Latency Benchmarks:**
   * Zero-shot vs. fine-tuned degradation when moving from **Sentinel-1** to **ISRO EOS-04** and **NISAR S-SAR**.
   * End-to-end throughput: seconds per full-scene GeoTIFF, tile inference latency (`ms/tile`), peak RAM (`MB`), and ONNX FP32 vs. FP16/INT8 size and speed.

---

## 9. Phased Execution Roadmap

| Phase | Core Deliverables | Exit / Pass Gate |
| :--- | :--- | :--- |
| **Phase 1: Data & Scaffold** | Repo setup, `shared/schemas.py`, `tiler.py`, `cfar_baseline.py`, Bhoonidhi + GFW tokens active, 2–3 EOS-04 scenes + LS-SSDD downloaded | `rasterio` inspects EOS-04 metadata; quick-look plot confirms valid coastal coverage |
| **Phase 2: Baseline & Ablations** | `filters.py` (Lee + coastline mask), CA-CFAR run on LS-SSDD scenes `11–15`, metrics logger | Baseline table logged: Open-Ocean vs. Inshore $F_1$ and False Alarms / $100\text{ km}^2$ |
| **Phase 3: DL Training & ONNX** | `train_colab.ipynb` (`YOLO11m` / `RT-DETR`), `infer_sahi.py`, `export_onnx.py` | DL outperforms CA-CFAR on inshore clutter at matched recall; ONNX export verified |
| **Phase 4: AIS Fusion & Transfer** | `gfw_client.py`, `matcher.py` (Evidence-Trace + azimuth compensation), EOS-04 / NISAR inference | GeoJSON report generated over Indian port (e.g., Mumbai / Vizag) |
| **Phase 5: Serving & Packaging** | FastAPI service, Docker image, Leaflet tactical map viewer, iDEX-style README & ablation charts | End-to-end reproducible demo running locally with clear visual evidence traces |

---

## 10. Risk Register & Mitigations

| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| **Bhoonidhi API throttling / offline archives** | Delayed data acquisition | Order 2–3 online `EOS-04_SAR(MRS)_L2B` scenes manually on Day 1; cache locally. |
| **xView3-SAR storage overload (\~1.4 TB)** | Colab/Drive crashes | Never download the full archive; use `LS-SSDD-v1.0` (\~2.5 GB) first, then a 15–20 scene `xView3` subset. |
| **Coarse EOS-04 resolution missing small boats** | Unfairly low recall | Explicitly scope product claims to $\ge 50\text{–}80\text{ m}$ commercial vessels; report length-stratified recall. |
| **Port / oil rig false alarms** | Unusable alert fatigue | Combine buffered OSM/GSHHG coastline masks with GFW fixed-infrastructure points + Evidence-Trace tiering. |
| **Moving-ship azimuth shift mismatch** | Compliant ships flagged dark | Apply anisotropic along-track matching ellipse ($\Delta x_{\text{az}}$) + dead-reckoning SOG/COG projection. |
| **Scene data leakage during training** | Inflated fake accuracy | Enforce strict **scene-ID splits** (never random tile splits) so train and test come from separate geographic/temporal swaths. |

---

## 11. Portfolio & README Presentation Guide

Structure the final GitHub repository `README.md` like an **iDEX / DRDO technical proposal**:

1. **Operational Problem & Indian Reference Context** (IOR choke points, monsoon cloud cover, EOS-04/NISAR open data).
2. **System Architecture Diagram** (the 3-stage pipeline + Evidence-Trace schema).
3. **Key Quantitative Results** (CA-CFAR vs. DL inshore/open-ocean table + False Alarms per $100\text{ km}^2$).
4. **Visual Evidence Gallery** (side-by-side SAR crop, land mask, detection box, and Leaflet map screenshot over Visakhapatnam/Mumbai High).
5. **Failure-Mode Analysis & Limitations** (honest discussion of sea-state clutter, resolution floor, and AIS coverage gaps).
6. **Reproducibility & Attribution** (exact environment commands, Docker run instructions, and `"Powered by Global Fishing Watch."`).