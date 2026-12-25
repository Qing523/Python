import serial 

HEADER=b'\xAA\x55'
TAIL=b'\x0D\x0A'
LEN = 13

# def int_b(v):
#     v = v & 0xFFFF
#     return bytes([v & 0xFF, (v >> 8) & 0xFF])
# def check(data):
#     result = 0
#     for byte in data:
#         result ^= byte
#         return result

# def build_packet(cmd,x,y,angle,flag):
#     buf = bytearray(13)
#     buf[0:2]   = HEADER
#     buf[2]     = cmd
#     buf[3:5]   = int_b(x)
#     buf[5:7]   = int_b(y)
#     buf[7:9]   = int_b(angle)
#     buf[9]     = flag
#     buf[10]    = check(buf[2:10])
#     buf[11:13] = TAIL
#     return bytes(buf)

def from_int_b(b0,b1):
    v= b0 |(b1 << 8)
    if v > 0x7FFF:
        v = v - 0x10000
    return v

def parse_packet(frame):
    if len(frame) != LEN:
        return None,"长度不对"
    if frame[0:2]!=HEADER:
        return None,"帧头不对"
    if frame[11:13]!=TAIL:
        return None,"帧尾不对"
    cs=0
    for byte in frame[2:10]:
        cs ^= byte
    if cs != frame[10]:
        return None,"校验不对"
    return{
        'cmd':frame[2],
        'x':from_int_b(frame[3],frame[4]),
        'y':from_int_b(frame[5],frame[6]),
        'angle':from_int_b(frame[7],frame[8]),
        'flag':frame[9],
    },None 

class FrameReader:
    def __init__(self):
        self.buffer=bytearray()
    def feed(self,data):
        self.buffer.extend(data)
        frames=[]
        while True:
            pos = self.buffer.find(HEADER)
            if pos == -1:
                    self.buffer=self.buffer[-1:]
                    break
            if pos > 0:
                self.buffer = self.buffer[pos:]
            if len(self.buffer)<LEN:
                break
            if self.buffer[11:13] != TAIL:
                self.buffer = self.buffer[1:]
                continue
            frames.append(bytes(self.buffer[:LEN]))
            self.buffer = self.buffer[LEN:]
        return frames
def main():
    port = 'COM6'
    ser = serial.Serial(port, 115200, timeout=0.05)
    print("开始监听", port, "按 Ctrl+C 退出")

    reader = FrameReader()

    while True:
        data = ser.read(ser.in_waiting or 1)
        if not data:
            continue
        for frame in reader.feed(data):
            pkt, err = parse_packet(frame)
            if err:
                print("坏帧:", err)
            else:
                print(f"cmd=0x{pkt['cmd']:02X}  "
                      f"x={pkt['x']:6d}  "
                      f"y={pkt['y']:6d}  "
                      f"angle={pkt['angle']:6d}  "
                      f"flag=0x{pkt['flag']:02X}")

if __name__ == '__main__' :
    try:
        main()
    except KeyboardInterrupt:
        print("程序已退出")