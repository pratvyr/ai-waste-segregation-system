# Hardware Design

## Bill of materials

| Component | Suggested part | Purpose |
| --- | --- | --- |
| AI host | Raspberry Pi 4/5 or laptop | Camera capture and TFLite inference |
| Camera | Pi Camera or USB webcam | Image of the item in the chamber |
| Microcontroller | ESP32 DevKit | Servo, buzzer, and sensor control |
| Servo | MG996R or similar high-torque servo | Rotates the sorting flap |
| Distance sensor | HC-SR04 ultrasonic sensor | Bin fill-level estimation |
| Lighting | White LED strip / ring light | Consistent images for the model |
| Power | 5 V, 3 A supply for Pi; separate 5–6 V supply for servo | Prevents servo current from resetting the controller |
| Structure | Acrylic, plywood, or 3D-printed chute and bins | Inspection chamber and segregated storage |
| Buzzer | Active 5 V buzzer | Completion and alert feedback |

## Wiring

| ESP32 pin | Connects to | Notes |
| --- | --- | --- |
| GPIO 13 | Servo signal | Servo power must come from its own 5–6 V supply |
| GPIO 5 | HC-SR04 TRIG | |
| GPIO 18 | HC-SR04 ECHO | Use a voltage divider: HC-SR04 echo is 5 V, ESP32 GPIO is 3.3 V |
| GPIO 21 | Buzzer positive | Buzzer negative to GND |
| GND | Servo supply GND, sensor GND, buzzer GND | All grounds must be common |

The AI host connects to the ESP32 with a USB cable and sends commands such as
`SORT:60` at 115200 baud.

## Mechanical layout

```text
                 Camera + LED ring
                       |
                [Inspection tray]
                       |
                  Sorting flap  <-- servo
              /    /    |    \    \    \
          Organic Paper Plastic Metal Glass E-waste
```

A practical first prototype uses a semicircular chute with six compartments.
The flap angle for each category is defined in
`src/waste_sorter/config.py`; calibrate the angles to the physical build
before fixing the dividers in place.

## Calibration checklist

1. Power the servo separately and confirm the ESP32 does not reset when the
   flap moves under load.
2. Send `PING` over serial and confirm the ESP32 replies `PONG`.
3. Send each `SORT:<angle>` command and mark where items actually land.
4. Adjust `BIN_ANGLES` until every category lands in its compartment.
5. Fix the camera and lighting; do not move them after collecting training
   images.
6. Measure the empty and full distance for each ultrasonic sensor and convert
   readings to fill percentage in the host application.

## Safety notes

- Add a guard or cover over the moving flap.
- Keep liquids away from the electronics and servo supply.
- Route e-waste and batteries to supervised collection, not compaction.
- Never place medical, chemical, sharp, or flammable waste in the prototype.
