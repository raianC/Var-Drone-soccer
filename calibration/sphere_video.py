
import cv2
import numpy as np
import os

PATH = os.getcwd()
IMAGE = "PATH/images/1_Capture_ecran_2026-09-21_093005.jpg"

# ====== skip des images dans la video ========

fps = 30    # can't be 0
frame_interval_ms = 1000 / fps  # Time per frame in ms
total_duration_ms = 30000

# =============================================

print(PATH)

webcam = cv2.VideoCapture(PATH + "/calibration/images/video_3drones.mp4")

pbm = False
# --- Paramètres de calibration (exemple fictif, à remplacer par vos valeurs réelles) ---
# Matrice intrinsèque de la caméra fisheye
K = np.array([[467.54381116140632, 0., 960.29996109763852],
                [0.,468.61733104011068, 479.74526904459299],
                [ 0., 0., 1. ]], dtype=np.float64)      # homogénéité

# Coefficients de distorsion fisheye (k1, k2, k3, k4)
D = np.array([-0.20561618293619571, 2.813057928302956, -6.4393307198612693,
       4.6069844941756664], dtype=np.float64)

# --- Charger l'image fisheye ---
ret, fisheye_img = webcam.read()
if fisheye_img is None:
    pbm = True
    raise FileNotFoundError("Image fisheye introuvable. Vérifiez le chemin.")

i=0
n=5
while not pbm:
    i += 1
    time_pos = i * n * frame_interval_ms
    if time_pos > total_duration_ms:
        break

    webcam.set(cv2.CAP_PROP_POS_MSEC, time_pos)
    ret, fisheye_img = webcam.read()

    h, w = fisheye_img.shape[:2]

    # --- Dimensions de la projection equirectangulaire ---
    sphere_w = 1920  # largeur de la sphère
    sphere_h = 960   # hauteur de la sphère


    # --- Création des coordonnées sphériques ---
    theta = np.linspace(-np.pi, np.pi, sphere_w)   # longitude
    phi = np.linspace(-np.pi/2, np.pi/2, sphere_h) # latitude
    theta_grid, phi_grid = np.meshgrid(theta, phi)

    # --- Conversion sphère -> coordonnées caméra ---
    # Direction 3D
    x = np.cos(phi_grid) * np.sin(theta_grid)
    y = np.sin(phi_grid)
    z = np.cos(phi_grid) * np.cos(theta_grid)

    # Normalisation
    xyz = np.stack((x, y, z), axis=-1)

    # --- Projection fisheye ---
    # OpenCV fisheye::projectPoints attend des points 3D
    points_3d = xyz.reshape(-1, 1, 3).astype(np.float64)
    points_2d, _ = cv2.fisheye.projectPoints(points_3d, np.zeros(3), np.zeros(3), K, D)
    print(points_2d.shape)
    # --- Remappage ---
    points_2d = points_2d.reshape(-1, 2)

    map_x = points_2d[:, 0].reshape(sphere_h, sphere_w).astype(np.float32)
    map_y = points_2d[:, 1].reshape(sphere_h, sphere_w).astype(np.float32)

    # Limiter aux dimensions de l'image source
    map_x = np.clip(map_x, 0, w - 1)
    map_y = np.clip(map_y, 0, h - 1)

    # --- Générer la projection equirectangulaire ---
    sphere_img = cv2.remap(fisheye_img, map_x, map_y, interpolation=cv2.INTER_LINEAR)

    # --- Affichage ---
    cv2.imshow("Projection sphérique", sphere_img)
    
    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
            break

webcam.release()
cv2.destroyAllWindows()
