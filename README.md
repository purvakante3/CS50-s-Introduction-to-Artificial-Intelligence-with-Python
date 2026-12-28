TRAFFIC SIGN CLASSIFICATION - CORRECTED PROJECT

1. Extract the project ZIP.
2. Open Command Prompt in the extracted traffic folder.
3. Install dependencies:
   python -m pip install -r requirements.txt
4. Keep your traffic-sign dataset in a folder with subfolders named 0, 1, ... 42.
5. Run training (replace gtsrb with your dataset folder name):
   python traffic.py gtsrb
6. To save the trained model:
   python traffic.py gtsrb model.keras

The dataset is not included in this ZIP. The program expects 43 numbered
category folders, each containing traffic-sign image files.
