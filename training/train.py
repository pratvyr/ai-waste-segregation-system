"""Train a MobileNetV2 waste classifier and export it to TensorFlow Lite.

Expected dataset layout:

    data/raw/
      organic/  paper/  plastic/  metal/  glass/  e_waste/

Each folder contains labelled .jpg or .png images of that material.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", required=True, help="dataset root directory")
    parser.add_argument("--output-dir", default="models", help="where to save outputs")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dataset_dir = Path(args.dataset)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not dataset_dir.is_dir():
        raise SystemExit(f"Dataset directory not found: {dataset_dir}")

    # Imported here so --help works without TensorFlow installed.
    import tensorflow as tf

    image_size = (224, 224)
    train_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        validation_split=0.2,
        subset="training",
        seed=42,
        image_size=image_size,
        batch_size=args.batch_size,
    )
    validation_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        validation_split=0.2,
        subset="validation",
        seed=42,
        image_size=image_size,
        batch_size=args.batch_size,
    )
    labels = train_ds.class_names
    print(f"Classes ({len(labels)}): {', '.join(labels)}")

    augmentation = tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.08),
            tf.keras.layers.RandomZoom(0.1),
            tf.keras.layers.RandomBrightness(0.15),
        ],
        name="augmentation",
    )

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(*image_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False  # Train only the classification head first.

    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(*image_size, 3)),
            augmentation,
            tf.keras.layers.Rescaling(1.0 / 255),
            base_model,
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(len(labels), activation="softmax"),
        ]
    )
    model.compile(
        optimizer=tf.keras.optimizers.Adam(args.learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=4, restore_best_weights=True
        )
    ]
    history = model.fit(
        train_ds,
        validation_data=validation_ds,
        epochs=args.epochs,
        callbacks=callbacks,
    )

    loss, accuracy = model.evaluate(validation_ds, verbose=0)
    print(f"Validation loss: {loss:.4f}")
    print(f"Validation accuracy: {accuracy:.2%}")

    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()

    (output_dir / "waste_classifier.tflite").write_bytes(tflite_model)
    (output_dir / "labels.txt").write_text("\n".join(labels) + "\n", encoding="utf-8")
    (output_dir / "training_history.json").write_text(
        json.dumps(
            {
                "labels": labels,
                "validation_loss": float(loss),
                "validation_accuracy": float(accuracy),
                "history": {
                    key: [float(value) for value in values]
                    for key, values in history.history.items()
                },
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Saved model, labels, and training history to {output_dir}/")


if __name__ == "__main__":
    main()
