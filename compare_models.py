import cv2
import os
import numpy as np
import face_recognition
import time


BASE_DIR = "accuracy_test"
DB_DIR = os.path.join(BASE_DIR, "database")
AUTH_DIR = os.path.join(BASE_DIR, "test_authorized")
IMP_DIR = os.path.join(BASE_DIR, "test_impostors")

STD_SIZE = (100, 100)

def train_opencv_model(algo_name):
    print(f"Training {algo_name} on database...")

    # Initialize specific model
    if algo_name == "LBPH":
        model = cv2.face.LBPHFaceRecognizer_create()
    elif algo_name == "Eigen":
        model = cv2.face.EigenFaceRecognizer_create()
    elif algo_name == "Fisher":
        model = cv2.face.FisherFaceRecognizer_create()

    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    faces = []
    ids = []
    label_map = {}
    current_id = 0

    # Iterate through database folder
    for filename in os.listdir(DB_DIR):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            path = os.path.join(DB_DIR, filename)
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

            # Detect face
            detected_faces = face_cascade.detectMultiScale(img, scaleFactor=1.1, minNeighbors=4
                                                           )
            for (x, y, w, h) in detected_faces:
                roi = img[y:y+h, x:x+w]

                if algo_name in ["Eigen", "Fisher"]:
                    roi = cv2.resize(roi, STD_SIZE)
                
                faces.append(roi)
                ids.append(current_id)

                name = os.path.splitext(filename)[0]
                label_map[current_id] = name
                current_id += 1

    if len(faces) == 0:
        print("Error: {algo_name} could not find faces in  database to train.")
        return None, None
    
    if algo_name == 'Fisher' and len(np.unique(ids)) < 2:
        print("Skipping Fisherfaces: Needs at least 2 different people in the database.")
        return None, None
    
    try:
        model.train(faces, np.array(ids))
        return model, label_map
    except Exception as e:
        print(f"Training Failed for {algo_name} Model: {e}")
        return None, None
    
# Generic Test Loop for OpenCV Models
def run_opencv_test(algo_name, threshold=None):
    print(f"\n STARTING MODEL: {algo_name}")

    # 1. Train
    model, label_map = train_opencv_model(algo_name)
    if not model: return 0, 0

    # 2. Test
    tp = 0; fn = 0; tn = 0; fp = 0
    start_time = time.time()
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    # Default Thresholds (Lower is stricter)
    if threshold is None:
        if algo_name == "LBPH":
            threshold = 100
        elif algo_name == "Eigen":
            threshold = 4000
        elif algo_name == "Fisher":
            threshold = 1000

    # --- Test Positive (Authorized Users) ---
    for filename in os.listdir(AUTH_DIR):
        path = os.path.join(AUTH_DIR, filename)
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        detected_faces = face_cascade.detectMultiScale(img, scaleFactor=1.1, minNeighbors=4)

        if len(detected_faces) == 0:
            fn += 1
            continue

        for (x, y, w, h) in detected_faces:
            roi = img[y:y+h, x:x+w]
            if algo_name in ["Eigen", "Fisher"]:
                roi = cv2.resize(roi, STD_SIZE)
            
            try:
                id_, confidence = model.predict(roi)
                if confidence < threshold:
                    predicted_name = label_map.get(id_, "Unknown")
                    if predicted_name in filename: tp += 1
                    else: fp += 1
                else:
                    fn += 1
            except:
                fn += 1

    # --- Test Negative (Impostors) ---
    for filename in os.listdir(IMP_DIR):
        path = os.path.join(IMP_DIR, filename)
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        detected_faces = face_cascade.detectMultiScale(img, scaleFactor=1.1, minNeighbors=4)

        if len(detected_faces) == 0:
            tn += 1
            continue

        for (x, y, w, h) in detected_faces:
            roi = img[y:y+h, x:x+w]
            if algo_name in ["Eigen", "Fisher"]:
                roi = cv2.resize(roi, STD_SIZE)

            try:
                id_, confidence = model.predict(roi)
                if confidence < threshold:
                    fp += 1
                else:
                    tn += 1
            except:
                tn += 1

    end_time = time.time()
    total_images = len(os.listdir(AUTH_DIR)) + len(os.listdir(IMP_DIR))

    accuracy = (tp + tn) / (tp + tn + fp + fn) * 100 if (tp + tn + fp + fn) > 0 else 0
    avg_time = (end_time - start_time) / total_images

    print(f"--- {algo_name} RESULTS ---")
    print(f"Accuracy: {accuracy:.2f}% | Avg Time: {avg_time:.4f}s")
    return accuracy, avg_time

# MODEL 4: DLIB
def run_dlib_test():
    print("\n STARTING MODEL: DLIB (Deep Learning)")

    known_encodings = []
    for filename in os.listdir(DB_DIR):
        img = face_recognition.load_image_file(os.path.join(DB_DIR, filename))
        enc = face_recognition.face_encodings(img)
        if enc:
            known_encodings.append(enc[0])

    tp = 0; fn = 0; tn = 0; fp = 0
    start_time = time.time()

    # --- Test Positive (Authorized Users) ---
    for filename in os.listdir(AUTH_DIR):
        img = face_recognition.load_image_file(os.path.join(AUTH_DIR, filename))
        encs = face_recognition.face_encodings(img)
        if encs:
            matches = face_recognition.compare_faces(known_encodings, encs[0], tolerance=0.45)
            if True in matches:
                tp += 1
            else:
                fn += 1
        else:
            fn += 1

    # --- Test Negative (Impostors) ---
    for filename in os.listdir(IMP_DIR):
        img = face_recognition.load_image_file(os.path.join(IMP_DIR, filename))
        encs = face_recognition.face_encodings(img)
        if encs:
            matches = face_recognition.compare_faces(known_encodings, encs[0], tolerance=0.45)
            if True in matches:
                fp += 1
            else:
                tn += 1
        else:
            tn += 1

    end_time = time.time()
    total = len(os.listdir(AUTH_DIR)) + len(os.listdir(IMP_DIR))
    accuracy = (tp + tn) / (tp + tn + fp + fn) * 100 if total > 0 else 0
    avg_time = (end_time - start_time) / total

    print(f"--- DLIB RESULTS ---")
    print(f"Accuracy: {accuracy:.2f}% | Avg Time: {avg_time:.4f}s")
    return accuracy, avg_time

if __name__ == "__main__":
    print("=== MODEL COMPARISON TEST ===")

    eigen_acc, eigen_time = run_opencv_test("Eigen")
    fisher_acc, fisher_time = run_opencv_test("Fisher")
    lbph_acc, lbph_time = run_opencv_test("LBPH")
    dlib_acc, dlib_time = run_dlib_test()

    print("\n" + "="*65)
    print(f"{'ALGORITHM':<20} | {'TYPE':<15} | {'ACCURACY (%)':<10} | {'SPEED/IMG':<10}")
    print("="*65)
    print(f"{'Eigenfaces':<20} | {'PCA (1991)':<15} | {eigen_acc:<.2f}%{'':<4} | {eigen_time:<.4f}s")
    print(f"{'Fisherfaces':<20} | {'LDA (1997)':<15} | {fisher_acc:<.2f}%{'':<4} | {fisher_time:<.4f}s")
    print(f"{'LBPH':<20} | {'Texture (2004)':<15} | {lbph_acc:<.2f}%{'':<4} | {lbph_time:<.4f}s")
    print("-"*65)
    print(f"{'DLIB':<20} | {'ResNet':<15} | {dlib_acc:<.2f}%{'':<4} | {dlib_time:<.4f}s")
    print("="*65)