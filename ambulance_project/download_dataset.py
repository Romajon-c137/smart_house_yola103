import os
from dotenv import load_dotenv
from roboflow import Roboflow

load_dotenv()

rf = Roboflow(api_key=os.getenv("ROBOFLOW_API_KEY"))

project = rf.workspace("fyp-my9ql").project("ambulances-model")
dataset = project.version(1).download("yolov8", location="./datasets/ambulances")

print("✅ Датасет скачан в ./datasets/ambulances")
