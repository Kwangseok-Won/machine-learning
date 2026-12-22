# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c11/b03_one_scan.py
import numpy as np

from room_scene import N_RAYS, lidar_scan, make_room, ray_angles

model, data = make_room()
pose = (2.75, 1.5, 0.0)                      # below the island, a robot facing the room's +x
clean = lidar_scan(model, data, pose)
rng = np.random.default_rng(0)
noisy = lidar_scan(model, data, pose, rng, noise=0.02)

print("Rays:", N_RAYS, "/ spacing:", np.rad2deg(ray_angles(N_RAYS)[1]), "deg")
for deg in [0, 90, 180, 270]:
    k = deg // 2
    print(f"{deg:3d} deg direction: true range {clean[k]:.3f} m, measured range {noisy[k]:.3f} m")
print("Nearest:", round(float(np.nanmin(clean)), 3), "m /",
      "farthest:", round(float(np.nanmax(clean)), 3), "m")
print("Standard deviation of the noise:", round(float(np.std(noisy - clean)), 4), "m")

# Standing in the room's corner (0.5, 7.5), walls farther than 8 m do not return
corner = lidar_scan(model, data, (0.5, 7.5, 0.0))
print("Rays that did not return in the corner:", int(np.isnan(corner).sum()), "rays")
