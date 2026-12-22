# Acne Model — Deployment Handover

## Current status

The experimental Acne model has completed training,
Float32 TFLite conversion and Kaggle runtime verification.

Validation numerical and functional parity: 178/178.
External conversion parity: 29/29.

Actual Raspberry Pi verification remains pending.

## Shahd

Responsible for Raspberry Pi integration, LiteRT verification,
camera integration, performance benchmarking and device testing.

Use the existing unified Smart Mirror environment.
Do not create a conflicting environment or install TensorFlow.

Do not modify the model, preprocessing or frozen thresholds.

## Omayma

Responsible for Flutter and Firebase integration.

Consume the three-field Acne result.
Do not run AI inference inside Flutter.

An unavailable result must not be converted into a negative
acne prediction.

## Limitations

This is an experimental model, not a medical diagnostic tool.

External false-positive errors remain.
Counting is approximate and localization accuracy is limited.
Independent generalization is not established.

Raspberry Pi compatibility and final system approval
remain pending actual device verification.
