"""Face detection helper for viewer.py (uses the Haar cascade bundled with OpenCV)."""
import cv2

_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def draw_face_box(img):
    """Draw a box around the largest face in img (BGR, modified in place).

    Returns the (x, y, w, h) of that face, or None if no face was found.
    """
    gray = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    faces = _cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
    return int(x), int(y), int(w), int(h)
