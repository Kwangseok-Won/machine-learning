"""One tensor read out of the ZIP archive by hand: 192 numbers of 4 bytes each."""
import struct
import zipfile

import torch

with zipfile.ZipFile("swingup_policy.pt") as archive:
    root = archive.namelist()[0].split("/")[0]
    raw = archive.read(f"{root}/data/1")
numbers = struct.unpack("<192f", raw)                       # "<" little-endian, "f" a 4-byte float
weight = torch.load("swingup_policy.pt", weights_only=True)["policy.mean_net.0.weight"]
print("first three numbers in the file:", [round(x, 4) for x in numbers[:3]])
print("first row of the weight        :", [round(x, 4) for x in weight[0].tolist()])
print("all 192 equal:", list(numbers) == weight.flatten().tolist())
