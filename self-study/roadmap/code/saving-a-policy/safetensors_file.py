"""The same numbers as a safetensors file, and its header read with the standard library alone."""
import json
import os
import struct

import torch
from safetensors.torch import load_file, save_file

state = torch.load("swingup_policy.pt", weights_only=True)
save_file(state, "swingup_policy.safetensors")
with open("swingup_policy.safetensors", "rb") as file:
    length = struct.unpack("<Q", file.read(8))[0]           # the first 8 bytes: how long the header is
    header = json.loads(file.read(length))
size = os.path.getsize("swingup_policy.safetensors")
print(f"{size:,} bytes = 8 + {length:,} (header) + {4 * 8963:,} (numbers)")
print("policy.log_std:", header["policy.log_std"])
restored = load_file("swingup_policy.safetensors")
print("all numbers equal:", all(torch.equal(restored[name], state[name]) for name in state))
