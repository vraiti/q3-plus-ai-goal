# This script was primarily AI-generated.
podman run --network=host quay.io/vraiti/scrap:ovms-no-k8s \
    --model_name=ovms-resnet50 \
    --port=8001 \
    --rest_port=8888 \
    --model_path=/models \
    --grpc_bind_address=0.0.0.0 \
    --rest_bind_address=0.0.0.0 \
    --layout=NHWC:NCHW
