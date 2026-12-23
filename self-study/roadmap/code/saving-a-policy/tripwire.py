"""A file that runs code while it is read. The code is harmless: it only prints a line."""
import torch


class Tripwire:
    def __reduce__(self):                              # pickle asks: how is this object built again?
        return print, ("this line was printed by the file while it was read",)


torch.save(Tripwire(), "tripwire.pt")
print("1) torch.load with weights_only=False")
torch.load("tripwire.pt", weights_only=False)
print("2) torch.load with weights_only=True")
try:
    torch.load("tripwire.pt", weights_only=True)
except Exception as error:
    print(type(error).__name__ + ":", str(error).split(". ")[0])
