# This script was primarily AI-generated.
import sys
import requests
import json
import os
from os.path import join
import time

n = 1000

with open('imagenet_class_index.json') as f:
    imagenet_labels = json.load(f)

def buildRequest(jpegPath):
    inferenceHeader = {
        "inputs": [
            {
                "name": "0",
                "shape": [1],
                "datatype": "BYTES",
            }
        ]
    }

    inferenceHeader = json.dumps(inferenceHeader).encode(encoding='utf-8', errors='strict')
    inferenceHeaderSize = len(inferenceHeader)
    
    inputSize = os.path.getsize(jpegPath)
    inputSizeBytes = inputSize.to_bytes(4,"little")
    body = inferenceHeader + inputSizeBytes + open(jpegPath, 'rb').read()
    bodySize = len(body)

    header = {
        'Content-Type': 'application/octet-stream',
        'Content-Length': f'{bodySize}',
        'Inference-Header-Content-Length': f'{inferenceHeaderSize}',
    }
   
    return header, body

def makeRequest(headers, body, url):
    url = f'http://{url}/v2/models/ovms-resnet50/infer'
    response = requests.post(url=url, headers=headers, data=body)
    return response

def postprocess(response):
    result = response.json()
    outputs = result.get('outputs', [])
    if outputs:
        output_data = outputs[0].get('data', [])
        if output_data:
            predicted_class = output_data.index(max(output_data))
            confidence = max(output_data)
            class_name = imagenet_labels[str(predicted_class)][1]
            return class_name.lower().replace('_','-')
    return None

url = sys.argv[1]

samples = [(label.split('.')[0], buildRequest(join('images',label))) for label in os.listdir('images')]

latencies = []
for i in range(n):
    label, sample = samples[i%len(samples)]
    print(f'Request {i} (image: {label})')
    try:
        start = time.perf_counter()
        response = makeRequest(sample[0], sample[1], url)
        stop = time.perf_counter()
        pred = postprocess(response)
        assert pred == label, f'{pred} == {label}'
        latencies.append(stop - start)
    except Exception as e:
        print(f'error on {label}: {e}')
        exit(1)

with open('results.txt','w') as fp:
    for latency in latencies:
        print(latency,file=fp)
