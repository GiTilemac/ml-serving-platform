"""Wrap a pretrained SegFormer (driving scenes) as a pyfunc model and register it as the champion.

Input: a table with an `image` column (base64 JPEG or PNG).
Output: a table with a `mask` column (base64 PNG, same size, one Cityscapes class id per pixel).
Weights licence: NVIDIA, non-commercial use only.
"""

import base64
import io
import os
import tempfile
from importlib.metadata import version

import mlflow
import numpy as np
import pandas as pd
import torch
from mlflow.models import infer_signature
from PIL import Image
from transformers import AutoImageProcessor, SegformerForSemanticSegmentation

MODEL_NAME = "segformer-cityscapes"
CHECKPOINT = "nvidia/segformer-b0-finetuned-cityscapes-512-1024"
REVISION = "7a91500a7086b805eeb868719ea5542a3e0bdeb3"
PACKAGES = ["mlflow", "numpy", "pandas", "pillow", "torch", "transformers"]


def encode_png(image: Image.Image) -> str:
    """Encode a PIL image as a base64 PNG."""
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode()


class SegformerModel(mlflow.pyfunc.PythonModel):
    def load_context(self, context):
        """Build the HF processor and model from the MLflow artifact."""
        path = context.artifacts["checkpoint"]
        self.processor = AutoImageProcessor.from_pretrained(path)
        self.model = SegformerForSemanticSegmentation.from_pretrained(path).eval()

    def predict(self, context, model_input, params=None):
        """Generate a mask for each input image."""
        return pd.DataFrame({"mask": [self._segment(i) for i in model_input["image"]]})

    def _segment(self, image_base64: str) -> str:
        """Decode a base64 image, segment it, and encode the mask as base64."""
        image = Image.open(io.BytesIO(base64.b64decode(image_base64))).convert("RGB")
        inputs = self.processor(images=image, return_tensors="pt")
        with torch.inference_mode():
            outputs = self.model(**inputs)
        size = (image.height, image.width)
        mask = self.processor.post_process_semantic_segmentation(outputs, [size])[0]
        return encode_png(Image.fromarray(mask.numpy().astype(np.uint8)))


# MLflow saves this file with the model and runs it again when loading.
mlflow.models.set_model(SegformerModel())


def main() -> None:
    os.environ.setdefault("MLFLOW_TRACKING_URI", "http://localhost:5000")
    # The repo's uv.lock describes the platform, not this model; use pip_requirements.
    os.environ.setdefault("MLFLOW_LOG_UV_FILES", "false")
    processor = AutoImageProcessor.from_pretrained(
        CHECKPOINT, revision=REVISION, size={"height": 512, "width": 1024}
    )
    model = SegformerForSemanticSegmentation.from_pretrained(
        CHECKPOINT, revision=REVISION
    )

    example = pd.DataFrame({"image": [encode_png(Image.new("RGB", (64, 32)))]})
    example_output = pd.DataFrame({"mask": [encode_png(Image.new("L", (64, 32)))]})

    mlflow.set_experiment("demo-models")
    with (
        # Staging area for MLFlow upload
        tempfile.TemporaryDirectory() as checkpoint,
        mlflow.start_run(run_name=MODEL_NAME),
    ):
        processor.save_pretrained(checkpoint)
        model.save_pretrained(checkpoint)
        info = mlflow.pyfunc.log_model(
            name=MODEL_NAME,
            python_model=__file__,
            artifacts={"checkpoint": checkpoint},
            signature=infer_signature(example, example_output),
            input_example=example,
            # MLflow's own detection misses pillow; "+cpu" builds are not on PyPI.
            pip_requirements=[f"{p}=={version(p).split('+')[0]}" for p in PACKAGES],
            registered_model_name=MODEL_NAME,
        )

    model_version = info.registered_model_version
    mlflow.MlflowClient().set_registered_model_alias(
        MODEL_NAME, "champion", model_version
    )
    print(f"Registered {MODEL_NAME} version {model_version} as champion")


if __name__ == "__main__":
    main()
