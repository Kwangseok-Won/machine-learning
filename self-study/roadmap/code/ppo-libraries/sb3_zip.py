"""What Stable-Baselines3 puts into the file that model.save() writes."""
import io
import json
import textwrap
import zipfile

import torch

with zipfile.ZipFile("swingup_sb3_0.zip") as archive:
    for entry in archive.infolist():
        print(f"{entry.filename:28s} {entry.file_size:7,d} bytes")
    settings = json.loads(archive.read("data"))
    policy = torch.load(io.BytesIO(archive.read("policy.pth")), weights_only=True)
wanted = ("n_steps", "batch_size", "n_epochs", "gamma", "gae_lambda", "num_timesteps")
print("settings:", ", ".join(f"{name}={settings[name]}" for name in wanted))
pickled = [name for name, value in settings.items()
           if isinstance(value, dict) and ":serialized:" in value]
print(textwrap.fill("kept as pickled objects: " + ", ".join(pickled), 100, subsequent_indent="    "))
for name, tensor in policy.items():
    print(f"{name:34s} {str(tuple(tensor.shape)):9s} {tensor.numel():6,d}")
print("together", sum(t.numel() for t in policy.values()), "numbers")
