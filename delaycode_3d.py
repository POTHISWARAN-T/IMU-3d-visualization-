import serial
import numpy as np
from vispy import app, scene
from vispy.scene.visuals import Box

# -----------------------------
# 1️⃣ SERIAL SETTINGS (CHANGE PORT IF NEEDED)
# -----------------------------
SERIAL_PORT = "COM6"   # <-- CHANGE TO YOUR PORT
BAUD = 115200

ser = serial.Serial(SERIAL_PORT, BAUD, timeout=0.01)

# -----------------------------
# 2️⃣ CREATE 3D WINDOW
# -----------------------------
canvas = scene.SceneCanvas(keys='interactive', size=(900, 700), show=True)
view = canvas.central_widget.add_view()
view.camera = scene.TurntableCamera(fov=45, distance=6)

# Add grid + axes
grid = scene.visuals.GridLines(parent=view.scene)
axis = scene.visuals.XYZAxis(parent=view.scene)

# -----------------------------
# 3️⃣ CREATE FILLED 3D BOX
# -----------------------------
box = Box(width=2.0, height=1.2, depth=0.6,
          color=(0.2, 0.7, 0.2, 1.0),  # green
          edge_color="black",
          parent=view.scene)

# Center the box
box.transform = scene.transforms.MatrixTransform()

# -----------------------------
# 4️⃣ HELPER: Euler → Rotation Matrix
# -----------------------------
def euler_to_matrix(roll, pitch, yaw):
    r = np.radians(roll)
    p = np.radians(pitch)
    y = np.radians(yaw)

    Rx = np.array([
        [1, 0, 0],
        [0, np.cos(r), -np.sin(r)],
        [0, np.sin(r),  np.cos(r)]
    ])

    Ry = np.array([
        [np.cos(p), 0, np.sin(p)],
        [0, 1, 0],
        [-np.sin(p), 0, np.cos(p)]
    ])

    Rz = np.array([
        [np.cos(y), -np.sin(y), 0],
        [np.sin(y),  np.cos(y), 0],
        [0, 0, 1]
    ])

    return Rz @ Ry @ Rx

# -----------------------------
# 5️⃣ REAL-TIME UPDATE LOOP
# -----------------------------
def update(ev):
    try:
        line = ser.readline().decode().strip()
        if not line:
            return

        values = line.split(",")
        if len(values) != 3:
            return

        roll = float(values[0])
        pitch = float(values[1])
        yaw = float(values[2])

        R = euler_to_matrix(roll, pitch, yaw)

        # Convert to 4x4 matrix for VisPy
        M = np.eye(4)
        M[:3, :3] = R

        box.transform.matrix = M

        # Color change with tilt
        if abs(roll) > 20 or abs(pitch) > 20:
            box.color = (1, 0, 0, 1)   # red
        elif abs(roll) > 10 or abs(pitch) > 10:
            box.color = (1, 1, 0, 1)   # yellow
        else:
            box.color = (0.2, 0.7, 0.2, 1)  # green

    except Exception as e:
        print("Read error:", e)

# -----------------------------
# 6️⃣ RUN APP (NO LAG)
# -----------------------------
timer = app.Timer(interval=0.01)  # 10 ms = smooth
timer.connect(update)
timer.start()

app.run()
