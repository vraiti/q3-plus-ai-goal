#!/bin/bash
# This script was primarily AI-generated.

set -eu

podman build . -f Containerfile.ResNet50 -t quay.io/vraiti/scrap:ovms-resnet50

dnf install -y microshift-ai-model-serving
dnf install -y microshift-ai-model-serving-release-info

systemctl restart microshift

oc create ns infer

OVMS_IMAGE="$(jq -r '.images | with_entries(select(.key == "ovms-image")) | .[]' /usr/share/microshift/release/release-ai-model-serving-"$(uname -i)".json)"

cp /usr/lib/microshift/manifests.d/050-microshift-ai-model-serving-runtimes/ovms-kserve.yaml ./ovms-kserve.yaml
sed -i "s,image: ovms-image,image: ${OVMS_IMAGE}," ./ovms-kserve.yaml

oc create -n infer -f ./ovms-kserve.yaml

oc create -n infer -f inference-service.yaml
oc expose svc -n infer ovms-resnet50-predictor
