"""
Shared constants for forensic analysis.
Centralizes configuration values to avoid duplication.
"""

# Suspicious file extensions that may indicate malicious activity
SUSPICIOUS_EXTENSIONS = [
    ".exe",
    ".bat",
    ".ps1",
    ".dll",
    ".scr",
    ".vbs",
    ".js",
    ".com",
    ".msi",
    ".sys",
    ".pif",
    ".cmd",
    ".jar",
    ".sh",
]

# Encryption signatures for detecting encrypted volumes/files
ENCRYPTION_SIGNATURES = {
    "truecrypt": b"TRUE",  # TrueCrypt magic bytes
    "veracrypt": b"VERA",  # VeraCrypt magic
    "bitlocker": b"VALID_TABLE",  # BitLocker metadata
    "luks": b"LUKS\xba\xbe",  # LUKS encryption
    "pgp": b"\x99",  # PGP encryption marker
}

# Network-related file extensions
NETWORK_ARTIFACT_EXTENSIONS = [
    ".pcap",
    ".pcapng",
    ".cap",  # Packet captures
    ".log",
    ".dat",  # Network logs
    ".db",
    ".sqlite",  # Network databases
]

# Default LLM endpoint
DEFAULT_LLM_ENDPOINT = "http://localhost:11434"
DEFAULT_LLM_MODEL = "llama2"
DEFAULT_LLM_TIMEOUT = 2  # seconds
DEFAULT_LLM_GENERATE_TIMEOUT = 120  # seconds for generation
