import struct
import zlib
import os

def create_png(width, height):
    # RGB red pixel
    pixel = b'\x00\x00\xff' 
    
    # Construct raw data: 0 filter byte + pixel data for each row
    raw_data = b"".join(b'\x00' + pixel * width for _ in range(height))
    
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data))

    # PNG signature
    png_sig = b"\x89PNG\r\n\x1a\n"
    
    # IHDR chunk
    # Width, Height, Bit depth (8), Color type (2=RGB), Compression (0), Filter (0), Interlace (0)
    ihdr_data = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    ihdr = chunk(b'IHDR', ihdr_data)
    
    # IDAT chunk
    idat = chunk(b'IDAT', zlib.compress(raw_data))
    
    # IEND chunk
    iend = chunk(b'IEND', b"")
    
    return png_sig + ihdr + idat + iend

def main():
    icon_path = os.path.join('extension', 'icon.png')
    with open(icon_path, 'wb') as f:
        f.write(create_png(128, 128))
    print(f"Created {icon_path}")

if __name__ == '__main__':
    main()
