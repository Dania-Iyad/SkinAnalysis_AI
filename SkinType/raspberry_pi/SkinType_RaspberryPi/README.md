# Smart Mirror — Skin Type Classification V1

Experimental Raspberry Pi deployment package.

## Primary model

models/skin_type_float32.tflite

## Alternative model

models/skin_type_float16.tflite

## Classes

0: dry
1: normal
2: oily

## Installation

Read documentation/installation_guide.md first.

## Model execution

    .venv/bin/python src/skin_type_inference.py --image face.jpg

## Camera

The camera uses Raspberry Pi system Python.
The classifier uses an isolated virtual environment.

## Status

Model conversion and deployment preprocessing were
verified on Kaggle x86_64.

ARM64 Python wheel files are included.

Physical Raspberry Pi and real mirror testing are pending.

This is an experimental academic prototype,
not a medical diagnostic system.
