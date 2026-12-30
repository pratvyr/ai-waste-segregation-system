# AI-Based Waste Segregation System

An embedded AI prototype that identifies common waste materials from a camera
image and directs each item into the correct bin using a servo-controlled
sorting flap.

The system is designed for campuses, offices, housing societies, and public
spaces where mixed waste makes recycling difficult. A camera captures the
item, a TensorFlow Lite model classifies it on-device, and an ESP32 moves the
sorting mechanism. Low-confidence items are sent to a manual-review position
instead of being guessed into the wrong bin.

> **Project status:** working software prototype and hardware design. The
> classifier must be trained and validated on locally collected images before
> reporting real-world accuracy.

## Waste categories

| Category | Examples | Servo angle |
| --- | --- | ---: |
| Organic | food scraps, leaves | 0° |
| Paper | paper, cardboard | 30° |
| Plastic | bottles, containers, packaging | 60° |
| Metal | cans, foil, small metal objects | 90° |
| Glass | bottles, jars | 120° |
| E-waste | batteries, cables, small electronics | 150° |
| Manual review | unknown or low-confidence items | 180° |

Hazardous waste should not be handled by an unattended prototype. Batteries
and electronics are separated for supervised collection.

## System architecture

```mermaid
flowchart LR
    A[Camera] --> B[Raspberry Pi / laptop]
    B --> C[TensorFlow Lite classifier]
    C --> D{Confidence high enough?}
    D -- Yes --> E[Sorting decision]
    D -- No --> F[Manual review]
    E --> G[ESP32 controller]
    F --> G
    G --> H[Servo sorting flap]
    H --> I[Segregated bins]
    J[Ultrasonic fill-level sensors] --> G
    G --> K[Full-bin alert]
```

## How it works

1. An item is placed in the inspection chamber.
2. The camera captures an image under controlled lighting.
3. A MobileNetV2-based model, converted to TensorFlow Lite, predicts the
   material and a confidence score.
4. Predictions below the configured threshold go to manual review.
5. The host sends a simple serial command such as `SORT:60` to the ESP32.
6. The ESP32 rotates the flap, waits for the item to drop, and returns home.
7. Ultrasonic sensors estimate bin fill level and raise an alert before a bin
   overflows.

## Repository structure

```text
.
├── data/                  # Dataset layout and collection guidance
├── docs/
│   └── hardware.md        # Bill of materials and wiring
├── firmware/
│   └── esp32_sorter/      # ESP32 servo and sensor firmware
├── src/waste_sorter/      # Classifier, controller, and CLI application
├── tests/                 # Hardware-independent unit tests
└── training/
    └── train.py           # Transfer-learning and TFLite export script
```

## Quick start: software demo

The demo does not need a camera, model, or hardware:

```bash
git clone https://github.com/pratvyr/ai-waste-segregation-system.git
cd ai-waste-segregation-system
PYTHONPATH=src python3 -m waste_sorter.app --demo-label plastic --confidence 0.93
```

Expected output:

```text
Prediction: plastic (93.0% confidence)
Decision: sort into plastic bin at 60 degrees
ESP32 command: SORT:60
```

Try a low-confidence item:

```bash
PYTHONPATH=src python3 -m waste_sorter.app --demo-label glass --confidence 0.42
```

It will be routed to manual review.

## Run the tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Train a model

Collect images using the layout in [`data/README.md`](data/README.md), then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-training.txt
python3 training/train.py \
  --dataset data/raw \
  --epochs 20 \
  --output-dir models
```

This produces:

- `models/waste_classifier.tflite`
- `models/labels.txt`
- `models/training_history.json`

## Run with a trained model

Install the runtime dependencies for your platform, then classify one image:

```bash
pip install -r requirements.txt
PYTHONPATH=src python3 -m waste_sorter.app \
  --image path/to/item.jpg \
  --model models/waste_classifier.tflite \
  --labels models/labels.txt
```

To send the decision to an ESP32 over USB serial:

```bash
PYTHONPATH=src python3 -m waste_sorter.app \
  --image path/to/item.jpg \
  --model models/waste_classifier.tflite \
  --labels models/labels.txt \
  --serial-port /dev/ttyUSB0
```

On Windows the port may look like `COM3`; on macOS it may look like
`/dev/tty.usbserial-*`.

## Hardware

See [`docs/hardware.md`](docs/hardware.md) for the bill of materials, wiring,
power notes, and mechanical layout. The ESP32 firmware is in
[`firmware/esp32_sorter/esp32_sorter.ino`](firmware/esp32_sorter/esp32_sorter.ino).

## Design decisions

- **On-device inference:** no waste images need to leave the device.
- **Confidence threshold:** uncertain items are reviewed by a person rather
  than contaminating a recycling stream.
- **Simple serial protocol:** the AI host and motor controller can be tested
  independently.
- **Fill-level sensing:** collection can be scheduled before bins overflow.
- **Modular categories:** bin angles and labels are configuration, not buried
  in the sorting logic.

## Limitations and safety

- Transparent plastic, dirty packaging, and multi-material objects are hard to
  classify from one image.
- Lighting and camera position strongly affect accuracy; collect training
  images inside the actual inspection chamber.
- Keep hands away from the moving flap during operation.
- Do not use this prototype for medical, chemical, sharp, or other hazardous
  waste.
- Validate the model on a held-out local test set and inspect the confusion
  matrix before deployment.

## Future improvements

- Add a load cell and inductive sensor to help distinguish metal and glass.
- Capture multiple views with a rotating inspection tray.
- Add a dashboard for fill levels, category counts, and collection alerts.
- Use active learning: send manual-review images for labelling and retrain.
- Add a conveyor and reject mechanism for higher throughput.

## Licence

MIT — see [`LICENSE`](LICENSE).
