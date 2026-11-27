# English rewrite of https://github.com/playideas/python-book/blob/main/build-src/vol3/v3c07/b07_uart_time.py
# To send one byte, UART uses 1 start bit + 8 data bits + 1 stop bit = 10 bits
BITS_PER_BYTE = 10
servo_count = 6


def transfer_time_us(n_bytes: int, baudrate: int) -> float:
    return n_bytes * BITS_PER_BYTE / baudrate * 1e6


# Two ways to 'write goals to 6 servos + read their present positions' in one cycle (in bytes)
separate = servo_count * (9 + 6) + servo_count * (8 + 8)     # WRITE and its reply, READ and its reply, servo by servo
synced = (7 + servo_count * 3 + 1) + (7 + servo_count + 1) + servo_count * 8   # one SYNC_WRITE, one SYNC_READ and 6 replies

for baudrate in [115_200, 1_000_000]:
    print(f"{baudrate:>9,}bps: one byte {transfer_time_us(1, baudrate):5.1f}us")
    for name, n_bytes in [("separate", separate), ("synced", synced)]:
        duration_us = transfer_time_us(n_bytes, baudrate)
        print(f"   {name:8s} {n_bytes:3d} bytes = {duration_us / 1000:5.2f}ms -> at most {1e6 / duration_us:5.0f}Hz, counting the wire alone")
