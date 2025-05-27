import face_recognition # type: ignore
import cv2
import numpy as np
import os

class FaceAuth:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.load_known_faces()

    def load_known_faces(self):
    
        if not os.path.exists('authorized_faces'):
            os.makedirs('authorized_faces')
            print("Please add authorized face images to the 'authorized_faces' directory")
            return

        # images from the authorized_faces
        for filename in os.listdir('authorized_faces'):
            if filename.endswith((".jpg", ".jpeg", ".png")):
                image_path = os.path.join('authorized_faces', filename)
                image = face_recognition.load_image_file(image_path)
                face_encodings = face_recognition.face_encodings(image)
                
                if face_encodings:
                    self.known_face_encodings.append(face_encodings[0])
                    self.known_face_names.append(filename.split('.')[0])

    def verify_face(self):
        video_capture = cv2.VideoCapture(0)
        if not video_capture.isOpened():
            print("Error: Could not access webcam")
            return None
        
        # Set camera resolution for better visibility
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        face_verified = False
        attempt_count = 0
        max_attempts = 50
        detected_name = None

        cv2.namedWindow('Face Authentication', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Face Authentication', 640, 480)

        while not face_verified and attempt_count < max_attempts:
            ret, frame = video_capture.read()
            if not ret:
                break

            # Add guide rectangle and text
            frame_height, frame_width = frame.shape[:2]
            center_x = frame_width // 2
            center_y = frame_height // 2
            guide_size = 200
            cv2.rectangle(frame, 
                         (center_x - guide_size, center_y - guide_size),
                         (center_x + guide_size, center_y + guide_size),
                         (255, 255, 255), 2)
            
            cv2.putText(frame, "Position your face in the box", 
                       (center_x - 150, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

            face_locations = face_recognition.face_locations(frame)
            face_encodings = face_recognition.face_encodings(frame, face_locations)

            for face_encoding in face_encodings:
                matches = face_recognition.compare_faces(
                    self.known_face_encodings, 
                    face_encoding,
                    tolerance=0.5
                )

                if True in matches:
                    match_index = matches.index(True)
                    detected_name = self.known_face_names[match_index]
                    face_verified = True
                    # Show success message
                    cv2.putText(frame, f"Welcome {detected_name}!", 
                               (center_x - 100, center_y + guide_size + 40),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.imshow('Face Authentication', frame)
                    cv2.waitKey(1500)  # Show success message for 1.5 seconds
                    break

            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                if detected_name:
                    cv2.putText(frame, detected_name, (left, top - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2)

            cv2.imshow('Face Authentication', frame)
            
            attempt_count += 1
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        video_capture.release()
        cv2.destroyAllWindows()
        return detected_name

    def register_new_face(self, username):
        video_capture = cv2.VideoCapture(0)
        if not video_capture.isOpened():
            print("Error: Could not access webcam")
            return False

        # Set camera resolution
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        cv2.namedWindow('Face Registration', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Face Registration', 640, 480)

        face_detected = False
        while not face_detected:
            ret, frame = video_capture.read()
            if not ret:
                break

            # Add guide rectangle and instructions
            frame_height, frame_width = frame.shape[:2]
            center_x = frame_width // 2
            center_y = frame_height // 2
            guide_size = 200
            cv2.rectangle(frame, 
                         (center_x - guide_size, center_y - guide_size),
                         (center_x + guide_size, center_y + guide_size),
                         (255, 255, 255), 2)

            # Add instructions
            cv2.putText(frame, "Position your face in the box", 
                       (center_x - 150, 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'Space' to capture", 
                       (center_x - 120, frame_height - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            
            face_locations = face_recognition.face_locations(frame)
            
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                if center_x - guide_size < left and right < center_x + guide_size and \
                   center_y - guide_size < top and bottom < center_y + guide_size:
                    cv2.putText(frame, "Face Detected!", (center_x - 60, center_y - guide_size - 20),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    face_detected = True

            cv2.imshow('Face Registration', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord(' ') and face_detected:
                # Save the face image
                filename = f"{username}.jpg"
                filepath = os.path.join('authorized_faces', filename)
                cv2.imwrite(filepath, frame)
                
                # Show success message
                cv2.putText(frame, "Registration Successful!", 
                           (center_x - 150, center_y + guide_size + 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow('Face Registration', frame)
                cv2.waitKey(1500)  # Show success message for 1.5 seconds
                
                # Update known faces
                image = face_recognition.load_image_file(filepath)
                face_encoding = face_recognition.face_encodings(image)[0]
                self.known_face_encodings.append(face_encoding)
                self.known_face_names.append(username)
                break

        video_capture.release()
        cv2.destroyAllWindows()
        return face_detected