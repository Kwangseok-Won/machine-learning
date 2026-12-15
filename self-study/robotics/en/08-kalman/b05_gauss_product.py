# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c08/b05_gauss_product.py
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["axes.unicode_minus"] = False


def normal_pdf(x: np.ndarray, mean: float, std: float) -> np.ndarray:
    return np.exp(-0.5 * ((x - mean) / std) ** 2) / (std * np.sqrt(2 * np.pi))


mean1, std1 = 10.0, 4.0      # pitch guessed by piling up the gyro (deg)
mean2, std2 = 16.0, 3.0      # pitch read from the accelerometer (deg)

# Formula: the result is pulled harder toward the side with the smaller variance (the more trustworthy one)
variance = 1 / (1 / std1**2 + 1 / std2**2)
mean = variance * (mean1 / std1**2 + mean2 / std2**2)
print(f"Formula: mean {mean:.2f} deg, std {np.sqrt(variance):.2f} deg")

# Check: multiply the two curves cell by cell, scale the area to 1, then measure the mean and standard deviation
x = np.linspace(-10, 40, 50001)
product = normal_pdf(x, mean1, std1) * normal_pdf(x, mean2, std2)
product /= np.trapezoid(product, x)
numeric_mean = np.trapezoid(x * product, x)
numeric_std = np.sqrt(np.trapezoid((x - numeric_mean) ** 2 * product, x))
print(f"Numeric: mean {numeric_mean:.2f} deg, std {numeric_std:.2f} deg")

fig, ax = plt.subplots(figsize=(7, 3))
ax.plot(x, normal_pdf(x, mean1, std1), label=f"gyro guess {mean1:.0f}±{std1:.0f} deg")
ax.plot(x, normal_pdf(x, mean2, std2), label=f"accelerometer {mean2:.0f}±{std2:.0f} deg")
ax.plot(x, product, color="black", lw=2, label=f"product of the two {mean:.1f}±{np.sqrt(variance):.1f} deg")
ax.set_xlim(-5, 30)
ax.set_xlabel("pitch (deg)")
ax.set_ylabel("density")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("gauss_product.png", dpi=200)
print("Saved: gauss_product.png")
