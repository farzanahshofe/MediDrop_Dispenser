import face_recognition
import os
import numpy as np

BASE_DIR = "accuracy_test"
DB_DIR = os.path.join(BASE_DIR, "database")
AUTH_DIR = os.path.join(BASE_DIR, "test_authorized")
IMP_DIR = os.path.join(BASE_DIR, "test_impostors")

TOLERANCE = 0.40

def load_database():
    known_encodings = []
    known_names = []

    print(f"Loading database from {DB_DIR}...")

    if not os.path.exists(DB_DIR):
        print(f"Database directory {DB_DIR} does not exist.")
        return [], []
    
    for filename in os.listdir(DB_DIR):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            path = os.path.join(DB_DIR, filename)
            try:
                img = face_recognition.load_image_file(path)
                encs = face_recognition.face_encodings(img)
                if encs:
                    known_encodings.append(encs[0])
                    name = os.path.splitext(filename)[0].lower()
                    known_names.append(name)
            except Exception as e:
                print(f"Error processing file {filename}: {e}")

    print(f"Database Loaded: {len(known_names)} entries.\n")
    return known_encodings, known_names

def run_evaluation():
    known_encodings, known_names = load_database()

    if not known_encodings:
        print("Database empty. Please ass photos to accuracy_test/database.")
        return
    
    # Metrics Counters
    tp = 0 # True Positive (Correct Match)
    fn = 0 # False Negative (Failed to recognise valid user)
    tn = 0 # True Negative (Correctly rejected stranger)
    fp = 0 # False Positive (Incorrectly matched stranger - DANGEROUS)

    print(f"--- STARTING TEST (Tolerance: {TOLERANCE}) ---\n")

    # 1. Test Authorised User
    print(f"Testing Authorized Users in {AUTH_DIR}...")
    for filename in os.listdir(AUTH_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')): continue

        path = os.path.join(AUTH_DIR, filename)
        img = face_recognition.load_image_file(path)
        unknown_encs = face_recognition.face_encodings(img)

        if not unknown_encs:
            print(f"No face found in {filename}. Skipping.")
            continue

        # Compare
        matches = face_recognition.compare_faces(known_encodings, unknown_encs[0], tolerance=TOLERANCE)
        distances = face_recognition.face_distance(known_encodings, unknown_encs[0])

        best_match_index = np.argmin(distances)

        if matches[best_match_index]:
            recognized_name = known_names[best_match_index]
            if recognized_name in filename.lower():
                tp += 1 # Successful match
            else:
                fp += 1 # Recognized as wrong person
                print(f"MISIDENTIFIED: {filename} as {recognized_name} (FP)")
        else:
            fn += 1 # Failed to recognize
            print(f"NOT RECOGNISED: {filename} (FN), Distance: {distances[best_match_index]:.2f}")

    # 2. Test Impostors
    print(f"\nTesting Impostors in {IMP_DIR}...")
    for filename in os.listdir(IMP_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')): continue

        path = os.path.join(IMP_DIR, filename)
        img = face_recognition.load_image_file(path)
        unknown_encs = face_recognition.face_encodings(img)

        if not unknown_encs:
            continue

        # Compare
        matches = face_recognition.compare_faces(known_encodings, unknown_encs[0], tolerance=TOLERANCE)

        best_match_index = np.argmin(distances)

        if True in matches:
            fp += 1 # Security Breach
            recognized_name = known_names[best_match_index]
            print(f"FALSE ACCEPTANCE: Stranger {filename} as {recognized_name}! (FP)")
        else:
            tn += 1 # Correctly rejected

    # --- Final Report ---
    total_valid_attempts = tp + fn + fp
    total_impostor_attempts = tn + fp

    total_pos_set = len(os.listdir(AUTH_DIR))
    total_neg_set = len(os.listdir(IMP_DIR))

    accuracy = (tp + tn) / (tp + tn + fp + fn) * 100
    far = fp / (fp + fn) * 100 if (fp + tn) > 0 else 0
    frr = fn / (fp + tp) * 100 if (fn + tp) > 0 else 0

    print("\n" + "="*40)
    print("BIOMETRIC PERFORMANCE REPORT")
    print("="*40)
    print(f"True Positives (Correct Entry): {tp}")
    print(f"True Negatives (Correct Rejection): {tn}")
    print(f"False Positives (Security Fail): {fp}")
    print(f"False Negatives (Usability Fail): {fn}")
    print("-"*40)
    print(f"ACCURACY: {accuracy:.2f}%")
    print(f"False Acceptance Rate (FAR): {far:.2f}%")
    print(f"FALSE REJECTION RATE (FRR): {frr:.2f}%")
    print("="*40)

if __name__ == "__main__":
    run_evaluation()