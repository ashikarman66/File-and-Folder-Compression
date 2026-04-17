import os
import zipfile
from pathlib import Path
import huffman

def collect_files(source_path):
    source_path = Path(source_path)
    files = []
    if source_path.is_file():
        files.append((source_path.name, source_path))
    elif source_path.is_dir():
        for root, dirs, filenames in os.walk(source_path):
            for filename in filenames:
                full_path = Path(root) / filename
                rel_path = full_path.relative_to(source_path)
                files.append((str(rel_path), full_path))
    else:
        raise ValueError("Source path does not exist")
    return files

def compress_to_zip(source_path, output_zip_path, progress_callback=None):
    files = collect_files(source_path)
    total_files = len(files)
    print(f"\n[Compression] Total files: {total_files}")
    with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_STORED) as zf:
        for idx, (rel_path, abs_path) in enumerate(files, 1):
            if progress_callback:
                progress_callback(idx, total_files, f"Compressing {rel_path}")
            with open(abs_path, 'rb') as f:
                original_data = f.read()
            print(f"\nFile: {rel_path} ({len(original_data)} bytes)")
            compressed_data = huffman.compress_bytes(original_data)
            zf.writestr(rel_path, compressed_data)
    print(f"[Compression] Archive saved to {output_zip_path}")

def decompress_zip(input_zip_path, output_dir, progress_callback=None):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n[Decompression] Reading {input_zip_path}")
    with zipfile.ZipFile(input_zip_path, 'r') as zf:
        members = [m for m in zf.infolist() if not m.is_dir()]
        total = len(members)
        for idx, member in enumerate(members, 1):
            original_name = member.filename
            if progress_callback:
                progress_callback(idx, total, f"Decompressing {original_name}")
            compressed_data = zf.read(member)
            original_data = huffman.decompress_bytes(compressed_data)
            target_path = output_dir / original_name
            target_path.parent.mkdir(parents=True, exist_ok=True)
            with open(target_path, 'wb') as f:
                f.write(original_data)
            print(f"  Restored {original_name} ({len(original_data)} bytes)")
    print(f"[Decompression] Restored to {output_dir}")