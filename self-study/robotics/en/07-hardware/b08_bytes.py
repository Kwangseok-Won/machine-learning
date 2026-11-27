# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b08_bytes.py
ticks = 2388
print("Low byte first (little):", ticks.to_bytes(2, "little").hex(" "))
print("High byte first (big)  :", ticks.to_bytes(2, "big").hex(" "))
print("Read the wrong way round:", int.from_bytes(ticks.to_bytes(2, "little"), "big"))

# Two ways to write the negative number -100 in 16 bits
sign_magnitude = 0x8000 | 100                     # the top bit is the sign, the rest is the size (Feetech position)
twos_complement = -100 & 0xFFFF                   # what most chips and Python's struct use
print(f"Sign-magnitude: {sign_magnitude:016b} = 0x{sign_magnitude:04x}")
print(f"2's complement: {twos_complement:016b} = 0x{twos_complement:04x}")
print("Sign-magnitude read as 2's complement:", int.from_bytes(sign_magnitude.to_bytes(2, "little"), "little", signed=True))
