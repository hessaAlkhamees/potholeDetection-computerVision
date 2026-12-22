"""
Pothole detection demo (Gradio).

Run it from the repository folder:
    python app.py
Optional settings (environment variables):
    WEIGHTS  path of the trained weights   (default: weights/best.pt)
    IMGSZ    image size used at test time  (default: 640)
"""
import os
import gradio as gr
from ultralytics import YOLO

WEIGHTS = os.environ.get("WEIGHTS", "weights/best.pt")
IMGSZ = int(os.environ.get("IMGSZ", "640"))

model = YOLO(WEIGHTS)      # load the trained YOLOv8n pothole model


def detect(image, conf):
    """Take a road photo and a confidence threshold, return the photo with the pothole boxes."""
    result = model.predict(image, conf=conf, imgsz=IMGSZ, verbose=False)[0]
    drawn = result.plot()[:, :, ::-1].copy()          # the drawn image is BGR, Gradio needs RGB
    return drawn, f"{len(result.boxes)} pothole(s) found"


demo = gr.Interface(
    fn=detect,
    inputs=[gr.Image(type="pil", label="Road photo"),
            gr.Slider(0.05, 0.9, value=0.25, step=0.05, label="Confidence threshold")],
    outputs=[gr.Image(label="Result"), gr.Text(label="Count")],
    title="Pothole detector (YOLOv8n)",
    description="Research demo for a course project. It is not a safety system. "
                "It was trained on close-up photos (Chitholian) and works worse on dashcam views.",
)

if __name__ == "__main__":
    demo.launch()
