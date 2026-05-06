# VR180 to FISHEYE190 Converter

Script to convert VR180 video into FISHEYE190

## Installation

You can run this code on Windows and Linux (not WSL2)

### Prerequisites

- Have the latest NVIDIA drivers installed and CUDA Toolkit 13.1

- Pip and venv

- FFmpeg 8 with NVENC/NVDEC/CUDA and OpenCL support

  <details>
  <summary>FFmpeg 8 Windows installation</summary>

  ```bash
  winget install --id Gyan.FFmpeg
  ```

  </details>

  <details>
  <summary>FFmpeg 8 Linux installation</summary>

  ```bash
  sudo apt update
  sudo apt install -y build-essential pkg-config git nasm yasm cmake libtool \
    libssl-dev zlib1g-dev libnuma-dev ocl-icd-opencl-dev \
    libx264-dev libx265-dev libvpx-dev libmp3lame-dev libopus-dev libvorbis-dev \
    libass-dev libfreetype6-dev libfdk-aac-dev

  mkdir -p ~/ffmpeg_sources && cd ~/ffmpeg_sources

  git clone --depth 1 https://github.com/FFmpeg/nv-codec-headers.git
  cd nv-codec-headers && sudo make install && cd ..

  git clone -b release/8.0 https://github.com/FFmpeg/FFmpeg.git ffmpeg
  cd ffmpeg

  CUDA_HOME=/usr/local/cuda
  CCAP=$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader | head -n1 | tr -d '. ')

  ./configure --prefix=/usr/local --bindir=/usr/local/bin \
    --enable-gpl --enable-version3 --enable-openssl \
    --enable-nonfree --enable-libfdk-aac \
    --enable-libx264 --enable-libx265 --enable-libvpx \
    --enable-libmp3lame --enable-libopus --enable-libvorbis \
    --enable-libass --enable-libfreetype \
    --enable-cuda-nvcc --enable-nvenc --enable-nvdec --enable-cuvid \
    --enable-opencl \
    --extra-cflags="-I${CUDA_HOME}/include" \
    --extra-ldflags="-L${CUDA_HOME}/lib64" \
    --nvccflags="-gencode arch=compute_${CCAP},code=sm_${CCAP} -O2"

  make -j"$(nproc)"
  sudo make install
  sudo ldconfig
  hash -r
  ```

  </details>

### Instructions

Go to your install directory and run the following commands:

Windows

```bash
git clone https://github.com/garrrrido/fisheye-converter.git
cd fisheye-converter
python -m venv .venv
.venv\Scripts\activate
pip install numpy
```

Linux

```bash
git clone https://github.com/garrrrido/fisheye-converter.git
cd fisheye-converter
python3 -m venv .venv
source .venv/bin/activate
pip install numpy
```

## Usage

```bash
python fisheye190_converter.py video.mp4
```

**Flags:**

- `--quality` : (default: high) FFmpeg cq settings for video encoding. Higher = better quality, larger file size. `ultra=18`, `high=24`, `normal=26`, `low=28`

- `--speed` : (default: normal) FFmpeg preset settings for video encoding. Slower = slower encoding, better quality. `slow=p6`, `normal=p4`, `fast=p2`

- `--interp` : (default: lanczos) Interpolation algorithm. Lanczos is the highest quality. You can use bilinear or bicubic too, but the speeds don't change much