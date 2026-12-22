"""sin, cos and other functions of Microsoft's C runtime (ucrtbase.dll, x64), called from Python on x86-64 Linux.

NumPy for Windows takes np.sin and np.cos of 64-bit numbers from this library. The class below maps the DLL into
memory (sections, relocations), lets every function that the DLL would import end the process, and calls the wanted
function through a few bytes of machine code that provide the stack space of the Windows calling convention.
The DLL is not part of this repository. The conda-forge package "ucrt" (win-64) contains it.
"""

import ctypes
import mmap
import struct

import numpy as np


class WindowsMath:
    def __init__(self, path: str, fma3: bool = True) -> None:
        with open(path, "rb") as f:
            raw = f.read()
        pe = struct.unpack_from("<I", raw, 0x3C)[0]
        assert raw[pe:pe + 4] == b"PE\0\0" and struct.unpack_from("<H", raw, pe + 4)[0] == 0x8664, "not an x64 DLL"
        n_sections, optional_size = struct.unpack_from("<H12xH", raw, pe + 6)
        optional = pe + 24
        image_base = struct.unpack_from("<Q", raw, optional + 24)[0]
        image_size, header_size = struct.unpack_from("<II", raw, optional + 56)
        directory = [struct.unpack_from("<II", raw, optional + 112 + 8 * k) for k in range(16)]

        rwx = mmap.PROT_READ | mmap.PROT_WRITE | mmap.PROT_EXEC
        self.image = mmap.mmap(-1, image_size, prot=rwx)
        self.code = mmap.mmap(-1, mmap.PAGESIZE, prot=rwx)
        self.base = ctypes.addressof(ctypes.c_char.from_buffer(self.image))
        self.image[:header_size] = raw[:header_size]
        for k in range(n_sections):
            address, size, offset = struct.unpack_from("<12xIII", raw, optional + optional_size + 40 * k)
            self.image[address:address + size] = raw[offset:offset + size]

        start, size = directory[5]                                   # relocations: the image is not at its wished address
        offset = start
        while offset < start + size:
            page, block = struct.unpack_from("<II", self.image, offset)
            for entry in struct.unpack_from(f"<{(block - 8) // 2}H", self.image, offset + 8):
                if entry >> 12 == 10:
                    where = page + (entry & 0xFFF)
                    value = struct.unpack_from("<Q", self.image, where)[0]
                    struct.pack_into("<Q", self.image, where, value + self.base - image_base)
            offset += block

        self.used = 0
        abort = self._machine_code(b"\x0f\x0b")                      # ud2: ends the process when an import is called
        offset = directory[1][0]                                     # imports
        while struct.unpack_from("<I", self.image, offset + 12)[0]:
            slot = struct.unpack_from("<I", self.image, offset + 16)[0]
            while struct.unpack_from("<Q", self.image, slot)[0]:
                struct.pack_into("<Q", self.image, slot, abort)
                slot += 8
            offset += 20

        table = directory[0][0]                                      # exports
        count, functions, names, ordinals = struct.unpack_from("<24xIIII", self.image, table)[0:4]
        self.exports = {}
        for k in range(count):
            name = struct.unpack_from("<I", self.image, names + 4 * k)[0]
            ordinal = struct.unpack_from("<H", self.image, ordinals + 2 * k)[0]
            text = self.image[name:self.image.find(b"\0", name)].decode()
            self.exports[text] = struct.unpack_from("<I", self.image, functions + 4 * ordinal)[0]
        # The start-up code of the DLL sets a flag when the CPU has FMA3, and sin and cos then take other variants. It does
        # not run here, so write the flag. _get_FMA3_enable reads it in its first instructions, which hold its address
        getter = self.exports["_get_FMA3_enable"]
        skip = 4 if self.image[getter:getter + 4] == b"\x33\xc0\x39\x05" else 2
        flag = getter + skip + 4 + struct.unpack_from("<i", self.image, getter + skip)[0]
        struct.pack_into("<i", self.image, flag, int(fma3))
        assert self._function("_get_FMA3_enable", ctypes.c_int, [])() == int(fma3)

    def _machine_code(self, code: bytes) -> int:
        start = self.used
        self.code[start:start + len(code)] = code
        self.used += (len(code) + 15) // 16 * 16
        return ctypes.addressof(ctypes.c_char.from_buffer(self.code)) + start

    def _function(self, name: str, result, arguments: list):
        """A caller for one function. Floating-point arguments and results are in the same registers on both systems."""
        target = struct.pack("<Q", self.base + self.exports[name])
        #        sub rsp, 40           mov rax, target         call rax       add rsp, 40           ret
        code = b"\x48\x83\xec\x28" + b"\x48\xb8" + target + b"\xff\xd0" + b"\x48\x83\xc4\x28" + b"\xc3"
        return ctypes.CFUNCTYPE(result, *arguments)(self._machine_code(code))

    def ufunc(self, name: str, n_arguments: int = 1):
        """The function applied to every element, like a NumPy function of 64-bit numbers."""
        function = elementwise(self._function(name, ctypes.c_double, [ctypes.c_double] * n_arguments))
        function.library = self                                      # the mapped DLL must live as long as the function
        return function


def elementwise(call):
    """Apply a function of Python numbers to every element of its (broadcast) arguments."""
    def function(*args):
        arrays = np.broadcast_arrays(*[np.asarray(a, dtype=np.float64) for a in args])
        values = [call(*numbers) for numbers in zip(*[a.ravel().tolist() for a in arrays], strict=True)]
        result = np.array(values, dtype=np.float64).reshape(arrays[0].shape)
        return result if result.ndim else result[()]
    return function
