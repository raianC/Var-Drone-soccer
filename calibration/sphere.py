
import cv2
import numpy as np
import os

PATH = os.getcwd()
IMAGE = PATH + "calibration/images/1_Capture_ecran_2026-09-21_093005.jpg"

print(PATH)
import goalsearch



# --- Paramètres de calibration (exemple fictif, à remplacer par vos valeurs réelles) ---
# Matrice intrinsèque de la caméra fisheye
K = np.array([[467.54381116140632, 0., 960.29996109763852],
                [0.,468.61733104011068, 479.74526904459299],
                [ 0., 0., 1. ]], dtype=np.float64)      # homogénéité

# Coefficients de distorsion fisheye (k1, k2, k3, k4)
D = np.array([-0.20561618293619571, 2.813057928302956, -6.4393307198612693,
       4.6069844941756664], dtype=np.float64)

# --- Charger l'image fisheye ---
fisheye_img = cv2.imread(PATH + "/Drone/images/train/1_Capture_ecran_2026-09-21_092958.jpg")
if fisheye_img is None:
    pbm = True
    raise FileNotFoundError("Image fisheye introuvable. Vérifiez le chemin.")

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


blue_mask,red_mask = goalsearch.goal_masks(sphere_img)
debug = sphere_img.copy()
for name, m, col in (("blue", blue_mask, (255, 0, 0)), ("red", red_mask, (0,0,255))):
    g = goalsearch.find_goal(m)
    print(name,g)
    if g:
        cv2.circle(debug,g[:2],g[2], col, 3)



# --- Affichage ---
cv2.imshow("Projection sphérique", sphere_img)

cv2.imshow("blue mask", blue_mask)
cv2.imshow("red mask", red_mask)
cv2.waitKey(0)
cv2.destroyAllWindows()
