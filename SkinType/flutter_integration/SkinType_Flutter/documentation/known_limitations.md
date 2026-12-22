# Known Limitations

- Experimental academic model.
- Not clinically validated.
- Dataset labels are not independently clinically verified.
- Original performance targets were not fully achieved.
- Original Keras independent test accuracy: 71.43%.
- Float32 validation accuracy: 73.36%.
- Float16 validation accuracy: 72.59%.
- TFLite conversion was evaluated on validation data.
- The independent test dataset was not reused.
- Float32 preserved all 259 Keras validation classifications.
- OpenCV preprocessing preserved all validation classifications
  of both TFLite variants.
- Face-focused facial skin images are required.
- Full camera frames with substantial background are outside
  the verified input conditions.
- Lighting, camera distance and image quality affect results.
- Confidence scores are not clinically calibrated.
- Only dry, normal and oily classes are supported.
- Combination skin is outside the model scope.
- Automatic face quality and positioning checks are not included.
- MediaPipe is excluded.
- ARM64 wheel compatibility was checked statically.
- Actual Raspberry Pi execution remains unverified.
- Camera capture remains unverified on hardware.
- Native system dependencies are not exhaustively verified.
- System and camera package versions are not locked.
- The synthetic image checks technical consistency only.
- This package is not production-ready.
