import face_recognition
import os
import numpy as np
import matplotlib.pyplot as plt

DATABASE_IMAGE = "static/patient_data/patient_images/intan.jpg"
TEST_DIR = "accuracy_test/test_distance"
TOLERANCE = 0.45

def run_robustness_test():
    print(f"Starting Robustness Test...")

    # 1. Load the Anchor Image
    print(f"Loading Anchor: {DATABASE_IMAGE}...")
    anchor_img = face_recognition.load_image_file(DATABASE_IMAGE)
    anchor_encoding = face_recognition.face_encodings(anchor_img)[0]

    results = {}

    # 2. Test each distance photo
    print("\nProcessing images...")
    for filename in os.listdir(TEST_DIR):
        if not filename.lower().endswith(('.png', '.jpg', '.jpeg')): continue

        # Extract distance from filename
        try:
            dist_cm = int(filename.replace("cm.jpg", "").replace("cm.png", "").replace("cm.jpeg", ""))
        except:
            print(f"Skipping {filename} (Naming format should be <distance>cm.jpg)")
            continue

        path = os.path.join(TEST_DIR, filename)

        test_img = face_recognition.load_image_file(path)
        test_encs = face_recognition.face_encodings(test_img)

        if not test_encs:
            print(f"{filename}: No face detected")
            results[dist_cm] = 1.0  # Mark as failed
            continue

        # Calculate Euclidean Distance
        # 0.0 = Perfect match, >0.45 = Fail, Lower is better
        face_dist = face_recognition.face_distance([anchor_encoding], test_encs[0])[0]
        results[dist_cm] = face_dist

        status = "PASS" if face_dist <= TOLERANCE else "FAIL"
        print(f"{dist_cm}cm: Score {face_dist:.4f} -> {status}")

    # 3. Sort Results by Distance
    sorted_distances = sorted(results.keys())
    sorted_scores = [results[d] for d in sorted_distances]

    # 4. Generate Graph
    print("\n Generating Graph...")
    plt.figure(figsize=(10, 6))
    plt.plot(sorted_distances, sorted_scores, marker='o', linestyle='-', color='b', label='Match Score')

    # Add Threshold Line
    plt.axhline(y=TOLERANCE, color='r', linestyle='--', label=f'Threshold ({TOLERANCE})')

    plt.title('Facial Recognition Robustness vs. Distance')
    plt.xlabel('Physical Distance (cm)')
    plt.ylabel('Face Distance Score (Lower is Better)')
    plt.grid(True)
    plt.legend()
    plt.ylim(0, 1.0)

    plt.savefig("robustness_graph.png")
    print("Graph saved as robustness_graph.png")

if __name__ == "__main__":
    run_robustness_test()
