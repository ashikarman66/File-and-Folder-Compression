import heapq
import struct

class HuffmanNode:
    def __init__(self, char=None, freq=0, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq

def build_huffman_tree(frequencies):
    heap = []
    for byte, freq in enumerate(frequencies):
        if freq > 0:
            heapq.heappush(heap, HuffmanNode(char=byte, freq=freq))
    if not heap:
        return None
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        parent = HuffmanNode(freq=left.freq + right.freq, left=left, right=right)
        heapq.heappush(heap, parent)
    return heap[0]

def generate_codes(node, code="", code_map=None):
    if code_map is None:
        code_map = {}
    if node.char is not None:
        code_map[node.char] = code
    else:
        if node.left:
            generate_codes(node.left, code + "0", code_map)
        if node.right:
            generate_codes(node.right, code + "1", code_map)
    return code_map

def compress_bytes(data):
    """
    Compress bytes using Huffman.
    If compressed size >= original size, return raw data with a flag.
    Output format:
        - First byte: 0x01 if Huffman compressed, 0x00 if raw stored.
        - Then compressed data (Huffman header + packed bits) or raw data.
    """
    if not data:
        return b'\x00'

    # Frequency analysis
    freq = [0] * 256
    for byte in data:
        freq[byte] += 1

    tree = build_huffman_tree(freq)
    if tree is None:
        return b'\x00' + data

    codes = generate_codes(tree)

    # Build header: frequencies (256*4) + original length (8)
    header = bytearray()
    for count in freq:
        header.extend(struct.pack('<I', count))
    header.extend(struct.pack('<Q', len(data)))

    # Encode bits
    bit_buffer = []
    for byte in data:
        bit_buffer.append(codes[byte])

    packed_data = bytearray()
    current_byte = 0
    bits_used = 0
    for code in bit_buffer:
        for bit in code:
            if bit == '1':
                current_byte |= (1 << (7 - bits_used))
            bits_used += 1
            if bits_used == 8:
                packed_data.append(current_byte)
                current_byte = 0
                bits_used = 0
    if bits_used > 0:
        packed_data.append(current_byte)

    compressed = bytes(header + packed_data)

    # Decide whether to use compression or store raw
    if len(compressed) >= len(data):
        print(f"  → Compression not beneficial (raw stored). Original: {len(data)} bytes, Compressed: {len(compressed)} bytes")
        return b'\x00' + data
    else:
        reduction = (1 - len(compressed)/len(data)) * 100
        print(f"  → Huffman compression successful! Reduction: {reduction:.1f}%")
        return b'\x01' + compressed

def decompress_bytes(compressed_data):
    if not compressed_data:
        return b''
    flag = compressed_data[0]
    body = compressed_data[1:]
    if flag == 0x00:
        return body

    if len(body) < 1024 + 8:
        raise ValueError("Corrupted compressed data")
    frequencies = []
    for i in range(256):
        freq = struct.unpack('<I', body[i*4:(i+1)*4])[0]
        frequencies.append(freq)
    original_len = struct.unpack('<Q', body[1024:1032])[0]
    packed_data = body[1032:]

    tree = build_huffman_tree(frequencies)
    if tree is None:
        return b''

    result = bytearray()
    node = tree
    bit_index = 0
    byte_index = 0
    total_bits = len(packed_data) * 8
    while len(result) < original_len and byte_index < len(packed_data):
        current_byte = packed_data[byte_index]
        for bit_pos in range(7, -1, -1):
            if bit_index >= total_bits or len(result) >= original_len:
                break
            bit = (current_byte >> bit_pos) & 1
            if bit == 0:
                node = node.left
            else:
                node = node.right
            if node.char is not None:
                result.append(node.char)
                node = tree
            bit_index += 1
        byte_index += 1
    return bytes(result)