# Daily Project Report — 2026-12-17

## Project
AI-Based Waste Segregation System

## Objective
Automatically identify common waste categories from an image and route each item to the correct bin, while sending uncertain items to manual review instead of guessing.

## How it works
1. A camera image is classified with a TensorFlow Lite model (MobileNetV2 transfer-learning training script included).
2. Categories: organic, paper, plastic, metal, glass, and e-waste.
3. If confidence is at least 70% and the target bin is below 90% full, the host sends a serial command such as `SORT:60` to an ESP32.
4. The ESP32 moves a servo diverter to that category's angle: organic 0°, paper 30°, plastic 60°, metal 90°, glass 120°, e-waste 150°.
5. Low-confidence, unknown, or full-bin items go to manual review at 180°.

## Hardware design
- ESP32 controller, servo diverter (signal on GPIO 13)
- HC-SR04 ultrasonic sensor for bin level (TRIG GPIO 5, ECHO GPIO 18)
- Buzzer on GPIO 21
- Full bill of materials, wiring, mechanical layout, calibration, and safety notes are in `docs/hardware.md`.

## Testing
- 7 hardware-independent unit tests cover label normalisation, unknown labels, invalid confidence, confident sorting, low-confidence routing, unknown-label routing, and full-bin routing.
- Result on 2026-12-17: **7 passed**.
- Demo: plastic at 93% confidence routes to the plastic bin (`SORT:60`); glass at 42% confidence routes to manual review (`SORT:180`).

## Limitations
- This is a software prototype and hardware design. No real-world classification accuracy is claimed.
- The classifier must be trained and validated on locally collected images before any accuracy figure is reported.
- Servo angles, bin-full sensing, and diverter mechanics need physical calibration on the built rig.

## Future improvements
- Collect a labelled local dataset and publish a confusion matrix.
- Add per-bin level sensing and a dashboard for fill levels.
- Add a reject/alert path when manual review is needed repeatedly.

## Status
Built and tested locally on 2026-12-17. Repository: `pratvyr/ai-waste-segregation-system`.
