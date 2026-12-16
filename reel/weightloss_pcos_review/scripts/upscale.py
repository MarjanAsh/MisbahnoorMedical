"""Real-ESRGAN x4plus (ONNX, fixed 128x128 tiles) with overlapping tiles and feathered blending.
Usage: python3 -I upscale.py MODEL.onnx IN OUT"""
import sys, numpy as np, onnxruntime as ort
from PIL import Image
M, IN, OUT = sys.argv[1:4]
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession(M, so, providers=["CPUExecutionProvider"])
im = np.asarray(Image.open(IN).convert("RGB")).astype(np.float32) / 255
H, W, _ = im.shape; T, OV = 128, 24; ST = T - OV
pad = np.pad(im, ((0, max(0, T - H)), (0, max(0, T - W)), (0, 0)), mode="reflect")
ys = list(range(0, max(1, H - T) + 1, ST)); xs = list(range(0, max(1, W - T) + 1, ST))
if ys[-1] != H - T: ys.append(H - T)
if xs[-1] != W - T: xs.append(W - T)
acc = np.zeros((H * 4, W * 4, 3), np.float32); wt = np.zeros((H * 4, W * 4, 1), np.float32)
r = np.minimum(np.arange(T * 4) + 0.5, T * 4 - np.arange(T * 4) - 0.5); r = np.clip(r / (OV * 2), 0.02, 1)
win = (r[:, None] * r[None, :])[..., None]
n = 0
for y in ys:
    for x in xs:
        t = pad[y:y + T, x:x + T].transpose(2, 0, 1)[None]
        o = s.run(None, {"image": t})[0][0].transpose(1, 2, 0)
        acc[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += o * win; wt[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += win; n += 1
out = np.clip(acc / np.maximum(wt, 1e-6), 0, 1)
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(OUT)
print(n, "tiles", W, "x", H, "->", W * 4, "x", H * 4)
