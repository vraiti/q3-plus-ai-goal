# KServe vs Podman Overhead Measurement Scripts

> **Note**: The scripts described in this document were primarily AI-generated.

This document details the Python and Bash scripts used to measure the performance overhead of KServe on Microshift compared to direct Podman deployment for OpenVINO Model Server running ResNet50 inference.

## Overview

The benchmarking workflow consists of:
1. Environment setup (Microshift installation)
2. Deployment configuration (KServe/RHOAI or Podman)
3. Test data preparation
4. Load testing and latency measurement
5. Statistical analysis

All scripts are located in `./pass` and were transferred to the VM via sshfs mount for execution.

## Setup Scripts

### install-microshift.sh

**Purpose**: Bootstraps a RHEL 9 system with Microshift (lightweight Kubernetes).

**Key operations**:
- Registers system with Red Hat subscription manager (org 11009103)
- Configures LVM storage on `/dev/vdb` for container volumes
- Sets up firewall rules for pod network (10.42.0.0/16) and metadata service (169.254.169.1)
- Enables RHOCP 4.19 and Fast Datapath repositories
- Pins RHEL to version 9.6
- Installs and starts Microshift
- Configures pull secret from `pull-secret.json`
- Sets up kubeconfig at `~/.kube/config`

**Dependencies**: Requires `pull-secret.json` in the same directory.

### install-rhoai.sh

**Purpose**: Deploys KServe with OpenVINO Model Server runtime on Microshift.

**Key operations**:
- Builds ResNet50 model container image using `Containerfile.ResNet50`
- Installs `microshift-ai-model-serving` packages
- Restarts Microshift to load AI model serving components
- Creates `infer` namespace
- Extracts OVMS image reference from release metadata
- Deploys ServingRuntime from `ovms-kserve.yaml` (modified with correct image)
- Creates InferenceService from `inference-service.yml`
- Exposes service via OpenShift route

**Dependencies**:
- `Containerfile.ResNet50`
- `inference-service.yml`
- Microshift must be installed and running

**Configuration files used**:
- `ovms-kserve.yaml`: ServingRuntime definition for OpenVINO Model Server with KServe protocol v2 support
- `inference-service.yml`: InferenceService resource pointing to ResNet50 model in OCI registry

## Configuration Scripts

### configure-dns.sh

**Purpose**: Configures local DNS resolution for the KServe inference endpoint.

**Key operations**:
- Queries Kubernetes for node IP address
- Retrieves the route hostname for `ovms-resnet50-predictor` in `infer` namespace
- Adds entry to `/etc/hosts` if not already present

**When to run**: After KServe deployment, before running client benchmarks.

### get-images.sh

**Purpose**: Downloads test images for inference benchmarking.

**Key operations**:
- Downloads 11 labeled JPEG images from OpenVINO model_server demo repository
- Images: airliner, arctic-fox, bee, coco, golden_retriever, gorilla, magnetic_compass, peacock, pelican, snail, zebra
- Saves to current directory (expected to be moved to `images/` subdirectory)

## Deployment Scripts

### run-podman.sh

**Purpose**: Runs OpenVINO Model Server directly via Podman (baseline deployment).

**Key operations**:
- Launches container `quay.io/vraiti/scrap:ovms-no-k8s`
- Uses host networking for minimal overhead
- Configures model serving on ports 8001 (gRPC) and 8888 (REST)
- Enables NHWC to NCHW layout conversion
- Model path: `/models` (assumed to be mounted or baked into image)

**Configuration**:
- Model name: `ovms-resnet50`
- Binds to all interfaces (0.0.0.0)
- No Kubernetes overhead

## Benchmarking Scripts

### client.py

**Purpose**: Primary load testing client that measures inference latency.

**Parameters**:
- `sys.argv[1]`: Target URL (hostname:port)

**Workflow**:
1. Loads ImageNet class labels from `imagenet_class_index.json`
2. Builds inference requests from all images in `images/` directory
3. Runs 1000 inference requests (cycling through available images)
4. Each request:
   - Constructs KServe v2 binary payload (inference header + JPEG data)
   - Sends POST to `/v2/models/ovms-resnet50/infer`
   - Measures latency using `time.perf_counter()`
   - Validates prediction matches image label
5. Writes latency measurements to `results.txt`

**Request format**:
- Protocol: KServe v2 REST with binary payload
- Content-Type: `application/octet-stream`
- Custom header: `Inference-Header-Content-Length`
- Body: JSON inference header + 4-byte size + raw JPEG bytes

**Validation**: Asserts predicted class matches filename, exits on mismatch.

**Output**: `results.txt` containing one latency value (seconds) per line.

## Analysis Scripts

### stats.py

**Purpose**: Computes statistical summary of latency measurements.

**Parameters**:
- `sys.argv[1]`: Path to results file (e.g., `results.txt`)

**Metrics calculated**:
- p50 (median)
- p75 (75th percentile)
- p90 (90th percentile)
- p99 (99th percentile)
- Standard deviation

**Output**: Formatted summary printed to stdout with 6 decimal places.

## Typical Workflow

### KServe Benchmark

```bash
# On VM
./install-microshift.sh
./install-rhoai.sh
./configure-dns.sh
./get-images.sh
mkdir images && mv *.jpeg images/

# Run benchmark
python3 client.py <route-hostname>:80

# Analyze
python3 stats.py results.txt
```

### Podman Benchmark

```bash
# On VM
./run-podman.sh  # in background

# Wait for model loading
curl http://localhost:8888/v2/health/ready

# Run benchmark
python3 client.py 192.168.122.184:8888

# Analyze
python3 stats.py results.txt
```

## Supporting Files

- `Containerfile.OpenVINO`: Dockerfile for OpenVINO base image (not directly referenced)
- `Containerfile.ResNet50`: Dockerfile for ResNet50 model packaging
- `imagenet_class_index.json`: ImageNet class ID to label mapping (1000 classes)
- `pull-secret.json`: Red Hat registry authentication
- `kserve-results.txt`, `podman-results.txt`: Output files from benchmarks

## Notes

- All network measurements use `time.perf_counter()` for high-resolution timing
- Both deployments use identical model and inference protocol for fair comparison
- NHWC:NCHW layout transformation is applied in both cases
- The client validates correctness before recording latency to ensure valid measurements
