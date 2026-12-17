"""Face-follow crop: the speaker frame (900x600) shows a window of the 1080x1920 source that tracks the face."""
import numpy as np

K = 900 / 1080          # source -> frame scale
CROP_H = 600 / K        # 720 source px
FACE_OFF = 440          # face-box centre sits this many source px below the crop top


class FaceCrop:
    def __init__(self, face):
        step = face["step"]
        self.ts = np.array([s["t"] for s in face["samples"]], dtype=float)
        self.cx = np.array([s["cx"] for s in face["samples"]], dtype=float)
        self.cy = np.array([s["cy"] for s in face["samples"]], dtype=float)
        win = max(3, int(round(2.0 / step)) | 1)
        pad = np.pad(self.cy, (win // 2, win // 2), mode="edge")
        cy_s = np.convolve(pad, np.ones(win) / win, mode="valid")
        self.crop_y = np.clip(cy_s - FACE_OFF, 0, 1920 - CROP_H)

    def y_at(self, t):
        return float(np.interp(t, self.ts, self.crop_y))
