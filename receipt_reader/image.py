"""Getting a clean, flat picture of a receipt."""

import cv2
import numpy as np

# a quadrilateral smaller than this share of the photo is a logo or a table
# edge, not the receipt
MIN_RECEIPT_SHARE = 0.2


def capture_frame(camera_id=0, display_width=960):
    """Show the camera and return the frame taken with 'c', or None after 'q'."""
    cap = cv2.VideoCapture(camera_id)
    if not cap.isOpened():
        print(f"cannot open camera {camera_id}")
        return None
    print("press 'c' to capture the receipt, 'q' to quit")
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("the camera stopped sending frames")
                return None
            ratio = display_width / frame.shape[1]
            cv2.imshow("Receipt Reader", cv2.resize(frame, None, fx=ratio, fy=ratio))
            key = cv2.waitKey(1) & 0xFF
            if key == ord("c"):
                return frame
            if key == ord("q"):
                return None
    finally:
        cap.release()
        cv2.destroyAllWindows()


def order_points(pts):
    """Sort four corners into top-left, top-right, bottom-right, bottom-left."""
    total = pts.sum(axis=1)
    diff = np.diff(pts, axis=1).ravel()
    corners = [pts[total.argmin()], pts[diff.argmin()], pts[total.argmax()], pts[diff.argmax()]]
    return np.array(corners, dtype="float32")


def find_receipt(image):
    """Corners of the largest four sided outline, or None if there is no clear one."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (7, 7), 0), 50, 150)
    edges = cv2.dilate(edges, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for contour in sorted(contours, key=cv2.contourArea, reverse=True)[:5]:
        if cv2.contourArea(contour) < MIN_RECEIPT_SHARE * gray.size:
            return None
        approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(approx) == 4:
            return order_points(approx.reshape(4, 2))
    return None


def rectify(image):
    """Warp the receipt flat. Returns the photo unchanged if no outline is found."""
    corners = find_receipt(image)
    if corners is None:
        return image
    tl, tr, br, bl = corners
    width = int(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl)))
    height = int(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl)))
    target = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype="float32"
    )
    return cv2.warpPerspective(image, cv2.getPerspectiveTransform(corners, target), (width, height))


def enhance(image):
    """Even out the lighting and remove noise before OCR."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    equalized = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(gray)
    denoised = cv2.fastNlMeansDenoising(equalized, h=10, templateWindowSize=7, searchWindowSize=21)
    return cv2.cvtColor(denoised, cv2.COLOR_GRAY2BGR)
