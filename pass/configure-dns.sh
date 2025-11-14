#!/bin/bash
# This script was primarily AI-generated.
set -eu

IP=$(oc get nodes -o json | jq -r '.items[0].status.addresses[0].address')
DOMAIN=$(oc get route -n infer ovms-resnet50-predictor -o=jsonpath="{ .status.ingress[0].host }")

if ! grep -q "$IP" /etc/hosts; then
  echo $IP   $DOMAIN >> /etc/hosts
fi
