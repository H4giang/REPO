import os, math, hashlib
import pefile
import re

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def file_entropy(data: bytes):
    if not data:
        return 0.0
    freq = [0]*256
    for b in data:
        freq[b] += 1
    entropy = 0.0
    length = len(data)
    for f in freq:
        if f == 0: continue
        p = f/length
        entropy -= p * math.log2(p)
    return entropy

def extract_ascii_strings(data: bytes, min_len=4):
    try:
        s = re.findall(rb"[ -~]{%d,}" % min_len, data)
        return [x.decode(errors="ignore") for x in s]
    except:
        return []

def is_pe(data: bytes):
    return data[:2] == b"MZ"

def extract_pe_features(data: bytes):
    feats = {}
    try:
        pe = pefile.PE(data=data, fast_load=True)
        pe.parse_data_directories(directories=[])
        feats["pe_sections"] = len(pe.sections) if hasattr(pe, "sections") else 0
        try:
            imports = sum(1 for _ in pe.DIRECTORY_ENTRY_IMPORT)
            feats["pe_imports"] = imports
        except:
            feats["pe_imports"] = 0
        feats["pe_timestamp"] = getattr(pe.FILE_HEADER, "TimeDateStamp", 0)
    except:
        feats["pe_sections"] = 0
        feats["pe_imports"] = 0
        feats["pe_timestamp"] = 0
    return feats

def extract_features_from_path(path):
    with open(path, "rb") as f:
        data = f.read()
    size = len(data)
    e = file_entropy(data)
    strings = extract_ascii_strings(data, min_len=4)
    num_strings = len(strings)
    null_ratio = data.count(b\"\\x00\")/size if size>0 else 0.0
    feats = {
        "size": size,
        "entropy": e,
        "num_strings": num_strings,
        "null_ratio": null_ratio,
        "sha256": sha256_bytes(data),
    }
    if is_pe(data):
        feats.update(extract_pe_features(data))
        feats["is_pe"] = 1
    else:
        feats["is_pe"] = 0
    return feats
