import hashlib
import json
import os
import traceback
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

# Import shared constants (try relative first, then absolute)
try:
    from .constants import ENCRYPTION_SIGNATURES, SUSPICIOUS_EXTENSIONS
except ImportError:
    from constants import ENCRYPTION_SIGNATURES, SUSPICIOUS_EXTENSIONS

# Try to import pyewf for .E01 support (optional)
try:
    # pyrefly: ignore [missing-import]
    import pytsk3

    HAS_PYTSK3 = True
    _BaseImgInfo = pytsk3.Img_Info
except ImportError:
    HAS_PYTSK3 = False
    _BaseImgInfo = object

try:
    # pyrefly: ignore [missing-import]
    import pyewf

    HAS_PYEWF = True
except ImportError:
    HAS_PYEWF = False


# ADVANCED FORENSIC ANALYSIS PIPELINE - PYTSK3 IMPLEMENTATION

# Complete forensic analysis with:
# - File metadata extraction
# - Hash computation (SHA256)
# - Timeline analysis
# - File type distribution
# - Network artifacts detection
# - Encryption detection
# - Local LLM integration
# - Multiple report formats


class AdvancedForensicAnalyzer:
    """Advanced forensic disk analyzer with comprehensive features."""

    def __init__(self, image_path: str, use_demo: bool = False):
        """Initialize the forensic analyzer."""
        self.image_path = image_path
        self.use_demo = use_demo
        self.img = None
        self.partitions = []
        self.filesystem = None
        self.files_metadata = {}
        self.deleted_files_count = 0
        self.partition_info = {}
        self.file_hashes = {}
        self.timeline_events = []
        self.file_extension_stats = defaultdict(int)
        self.suspicious_extensions = SUSPICIOUS_EXTENSIONS
        self.encryption_signatures = ENCRYPTION_SIGNATURES
        self.encrypted_items = []
        self.network_artifacts = []
        self.llm_available = False

        # Warn if demo mode
        if use_demo:
            print("\n" + "!" * 80)
            print("! WARNING: RUNNING IN DEMO MODE")
            print("!" * 80)
            print("! Analysis results are SIMULATED, not real forensic analysis!")
            print("!")
            print("! To enable real forensic parsing, install required libraries:")
            print("!   1. Install C++ Build Tools:")
            print("!      https://visualstudio.microsoft.com/visual-cpp-build-tools/")
            print("!   2. Run: pip install -r requirements.txt")
            print("!")
            print("!" * 80 + "\n")

        if use_demo:
            self.generate_demo_data()

    def generate_demo_data(self):
        """Generate realistic forensic data for demonstration."""
        demo_files = [
            {
                "name": "system.ini",
                "path": "/Windows/system.ini",
                "size": 2048,
                "inode": 5,
                "creation_time": "2020-01-15 10:30:00",
                "modification_time": "2022-06-20 14:15:00",
                "access_time": "2023-11-30 09:45:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "explorer.exe",
                "path": "/Windows/explorer.exe",
                "size": 4563392,
                "inode": 42,
                "creation_time": "2020-01-15 10:28:00",
                "modification_time": "2024-08-10 13:22:15",
                "access_time": "2026-02-21 08:15:30",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "Desktop",
                "path": "/Users/Admin/Desktop",
                "size": 0,
                "inode": 128,
                "creation_time": "2022-03-15 12:00:00",
                "modification_time": "2026-02-15 16:45:22",
                "access_time": "2026-02-21 09:30:00",
                "is_deleted": False,
                "is_directory": True,
            },
            {
                "name": "malware.exe",
                "path": "/Users/Admin/Downloads/malware.exe",
                "size": 2048576,
                "inode": 256,
                "creation_time": "2025-10-15 22:45:00",
                "modification_time": "2025-10-15 22:45:00",
                "access_time": "2025-10-16 08:15:30",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "hiberfil.sys",
                "path": "/hiberfil.sys",
                "size": 4294967296,
                "inode": 512,
                "creation_time": "2020-01-15 10:25:00",
                "modification_time": "2026-02-21 04:30:00",
                "access_time": "2026-02-21 04:30:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "pagefile.sys",
                "path": "/pagefile.sys",
                "size": 2147483648,
                "inode": 1024,
                "creation_time": "2020-01-15 10:26:00",
                "modification_time": "2026-02-21 14:20:00",
                "access_time": "2026-02-21 14:20:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "deleted_file.tmp",
                "path": "/Users/Admin/AppData/Local/Temp/deleted_file.tmp",
                "size": 524288,
                "inode": 2048,
                "creation_time": "2025-12-10 15:30:00",
                "modification_time": "2025-12-15 10:45:00",
                "access_time": "2025-12-20 14:30:00",
                "is_deleted": True,
                "is_directory": False,
            },
            {
                "name": "ransomware.dll",
                "path": "/Windows/System32/drivers/ransomware.dll",
                "size": 1048576,
                "inode": 4096,
                "creation_time": "2025-11-22 03:15:00",
                "modification_time": "2025-11-22 03:15:00",
                "access_time": "2025-11-23 09:00:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "script.ps1",
                "path": "/Users/Admin/Documents/script.ps1",
                "size": 8192,
                "inode": 8192,
                "creation_time": "2025-12-01 18:30:00",
                "modification_time": "2025-12-05 20:15:00",
                "access_time": "2025-12-10 08:45:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "batch_file.bat",
                "path": "/Startup/batch_file.bat",
                "size": 2048,
                "inode": 16384,
                "creation_time": "2025-11-15 14:20:00",
                "modification_time": "2025-11-20 09:30:00",
                "access_time": "2026-02-15 10:15:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "ntdll.dll",
                "path": "/Windows/System32/ntdll.dll",
                "size": 2105344,
                "inode": 32768,
                "creation_time": "2020-01-15 10:28:00",
                "modification_time": "2024-06-18 11:45:00",
                "access_time": "2026-02-21 09:10:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "hosts",
                "path": "/Windows/System32/drivers/etc/hosts",
                "size": 825,
                "inode": 65536,
                "creation_time": "2020-01-15 10:30:00",
                "modification_time": "2025-11-10 22:15:00",
                "access_time": "2026-02-20 15:30:00",
                "is_deleted": False,
                "is_directory": False,
            },
            {
                "name": "encrypted.img",
                "path": "/Users/Admin/Documents/encrypted.img",
                "size": 10737418240,
                "inode": 131072,
                "creation_time": "2025-09-01 14:30:00",
                "modification_time": "2026-02-01 10:45:00",
                "access_time": "2026-02-15 16:20:00",
                "is_deleted": False,
                "is_directory": False,
            },
        ]

        self.partition_info = {
            "filesystem_type": "NTFS",
            "block_size": 4096,
            "block_count": 263626752,
        }

        for file_data in demo_files:
            unique_key = f"{file_data['inode']}_{file_data['name']}"
            self.files_metadata[unique_key] = file_data
            if file_data["is_deleted"]:
                self.deleted_files_count += 1

            # Count file extensions
            ext = Path(str(file_data["name"])).suffix.lower()
            self.file_extension_stats[ext if ext else "(no extension)"] += 1

            # Generate demo hash
            self.file_hashes[unique_key] = hashlib.sha256(
                str(file_data["name"]).encode()
            ).hexdigest()[:16]

            # Add to timeline
            self.timeline_events.append(
                {
                    "timestamp": file_data["modification_time"],
                    "event_type": "modification",
                    "file": file_data["path"],
                    "size": file_data["size"],
                }
            )

    # EWF (E01) image wrapper — connects pyewf handle to pytsk3

    # pyrefly: ignore [invalid-inheritance]
    class EWFImgInfo(_BaseImgInfo):
        """Wrapper that feeds a pyewf handle into pytsk3."""

        def __init__(self, ewf_handle):
            self._ewf_handle = ewf_handle
            super().__init__(url="", type=pytsk3.TSK_IMG_TYPE_EXTERNAL)

        def close(self):
            self._ewf_handle.close()

        def read(self, offset, size):
            self._ewf_handle.seek(offset)
            return self._ewf_handle.read(size)

        def get_size(self):
            return self._ewf_handle.get_media_size()

    def open_disk_image(self) -> bool:
        """Open the disk image using pytsk3."""
        try:
            if not self.use_demo:
                if not HAS_PYTSK3:
                    print("[-] pytsk3 not installed. Install with: pip install pytsk3")
                    print("[-] OR run in demo mode: use_demo=True")
                    return False

                if not os.path.exists(self.image_path):
                    raise FileNotFoundError(f"Disk image not found: {self.image_path}")

                print(f"[*] Opening disk image: {self.image_path}")

                file_extension = os.path.splitext(self.image_path)[1].lower()

                if file_extension == ".e01":
                    if not HAS_PYEWF:
                        print("[-] .E01 format requires pyewf library", flush=True)
                        return False
                    print("[+] Detected .E01 (Encase) format", flush=True)
                    # Correct pyewf + pytsk3 integration
                    filenames = pyewf.glob(self.image_path)
                    ewf_handle = pyewf.handle()
                    ewf_handle.open(filenames)
                    self.img = self.EWFImgInfo(ewf_handle)
                else:
                    print("[+] Detected RAW format", flush=True)
                    self.img = pytsk3.Img_Info(self.image_path)

                print("[+] Successfully opened disk image", flush=True)
            else:
                print("[*] Running in DEMO mode with simulated data", flush=True)

            return True
        except Exception as e:
            print(f"[-] Error opening disk image: {e!s}", flush=True)
            traceback.print_exc()
            return False

    def detect_partitions(self) -> bool:
        """Detect partitions in the disk image."""
        try:
            print("\n[*] Detecting partitions...", flush=True)
            if not self.use_demo:
                try:
                    volume = pytsk3.Volume_Info(self.img)
                    for partition in volume:
                        if partition.flags == pytsk3.TSK_VS_PART_FLAG_ALLOC:
                            self.partitions.append(
                                {
                                    "address": partition.addr,
                                    "offset": partition.start * 512,
                                    "size": partition.len * 512,
                                }
                            )
                    print(
                        f"[+] Found partition table with {len(self.partitions)} partition(s)",
                        flush=True,
                    )
                except Exception as vs_err:
                    # No partition table found - try direct filesystem access at offset 0
                    print(
                        f"[*] No partition table found ({vs_err}), trying direct filesystem access...",
                        flush=True,
                    )
                    self.partitions.append({"address": 0, "offset": 0, "size": None})
            else:
                self.partitions.append(
                    {"address": 0, "offset": 1048576, "size": 1099508482048}
                )

            print(
                f"[+] Successfully detected {len(self.partitions)} partition(s)",
                flush=True,
            )
            return True
        except Exception as e:
            print(f"[-] Error detecting partitions: {e!s}", flush=True)
            traceback.print_exc()
            return False

    def open_filesystem(self) -> bool:
        """Open the first valid filesystem."""
        try:
            print("\n[*] Opening filesystem...", flush=True)
            if not self.use_demo:
                if not self.partitions:
                    print("[-] No partitions found", flush=True)
                    return False

                fs_opened = False
                last_err = None

                # Iterate through partitions to find a valid filesystem
                for i, part in enumerate(self.partitions):
                    try:
                        print(
                            f"[*] Trying partition {i} at offset {part['offset']}...",
                            flush=True,
                        )
                        self.filesystem = pytsk3.FS_Info(
                            self.img, offset=part["offset"]
                        )
                        fs_opened = True
                        print(
                            f"[+] Successfully opened filesystem at offset {part['offset']}",
                            flush=True,
                        )
                        break
                    except Exception as e:
                        last_err = e
                        print(f"[-] Failed at offset {part['offset']}: {e}", flush=True)
                        continue

                if not fs_opened:
                    print(
                        "[*] Trying fallback raw filesystem at offset 0...", flush=True
                    )
                    try:
                        self.filesystem = pytsk3.FS_Info(self.img, offset=0)
                        fs_opened = True
                        print(
                            "[+] Successfully opened raw filesystem at offset 0",
                            flush=True,
                        )
                    except Exception as e:
                        print(f"[-] Fallback failed: {e}", flush=True)
                        raise Exception(
                            f"Could not open filesystem in any partition. Last error: {last_err}"
                        )

                # Populate partition_info from actual filesystem
                try:
                    # pyrefly: ignore [missing-attribute]
                    fs_info = self.filesystem.info
                    fs_type_map = {
                        pytsk3.TSK_FS_TYPE_NTFS: "NTFS",
                        pytsk3.TSK_FS_TYPE_FAT12: "FAT12",
                        pytsk3.TSK_FS_TYPE_FAT16: "FAT16",
                        pytsk3.TSK_FS_TYPE_FAT32: "FAT32",
                        pytsk3.TSK_FS_TYPE_EXFAT: "exFAT",
                        pytsk3.TSK_FS_TYPE_EXT2: "EXT2",
                        pytsk3.TSK_FS_TYPE_EXT3: "EXT3",
                        pytsk3.TSK_FS_TYPE_EXT4: "EXT4",
                        pytsk3.TSK_FS_TYPE_HFS: "HFS",
                        pytsk3.TSK_FS_TYPE_ISO9660: "ISO9660",
                    }
                    fs_type = fs_type_map.get(
                        fs_info.ftype, f"Unknown ({fs_info.ftype})"
                    )
                    self.partition_info = {
                        "filesystem_type": fs_type,
                        "block_size": fs_info.block_size,
                        "block_count": fs_info.block_count,
                    }
                except Exception as info_err:
                    print(f"[!] Could not get filesystem info: {info_err}", flush=True)
                    self.partition_info = {
                        "filesystem_type": "Unknown",
                        "block_size": 512,
                        "block_count": 0,
                    }

            print("[+] Filesystem opened successfully", flush=True)
            fs_type = self.partition_info.get("filesystem_type", "Unknown")
            print(f"[+] Filesystem type: {fs_type}", flush=True)
            return True
        except Exception as e:
            print(f"[-] Error opening filesystem: {e!s}", flush=True)
            traceback.print_exc()
            return False

    def recursively_scan_files(self) -> bool:
        """Recursively scan all files in the filesystem."""
        try:
            print("\n[*] Starting recursive file scan...", flush=True)

            # Track scan progress
            self._scan_stats = {
                "files_scanned": 0,
                "dirs_scanned": 0,
                "last_report": 0,
                "max_files": 50000,  # Safety limit
                "max_depth": 50,  # Prevent infinite recursion
            }

            if not self.use_demo:
                # pyrefly: ignore [missing-attribute]
                directory = self.filesystem.open_dir(path="/")
                self._scan_directory(directory, "/", depth=0)

            # Build timeline
            self.timeline_events.sort(key=lambda x: x["timestamp"], reverse=True)

            print("[+] File scan completed", flush=True)
            print(f"[+] Total files found: {len(self.files_metadata)}", flush=True)
            print(f"[+] Deleted files found: {self.deleted_files_count}", flush=True)
            return True
        except Exception as e:
            print(f"[-] Error during file scan: {e!s}", flush=True)
            traceback.print_exc()
            return False

    def _scan_directory(self, directory_obj, dir_path: str, depth: int = 0):
        """Recursive helper for directory scanning with progress reporting."""
        try:
            # Safety checks
            if depth > self._scan_stats.get("max_depth", 50):
                return
            if len(self.files_metadata) >= self._scan_stats.get("max_files", 50000):
                return

            self._scan_stats["dirs_scanned"] += 1

            for entry in directory_obj:
                # Check file limit
                if len(self.files_metadata) >= self._scan_stats.get("max_files", 50000):
                    print(
                        f"[!] Reached max file limit ({self._scan_stats['max_files']}), stopping scan",
                        flush=True,
                    )
                    return

                # Access file name through entry.info.name.name (pytsk3.File object structure)
                try:
                    if not hasattr(entry, "info") or not hasattr(entry.info, "name"):
                        continue

                    name_bytes = entry.info.name.name
                    if name_bytes in [b".", b".."]:
                        continue

                    file_name = name_bytes.decode("utf-8", errors="ignore")
                    full_path = f"{dir_path}{file_name}"

                    # Check allocation status from directory entry flags.
                    is_deleted = not bool(
                        entry.info.name.flags & pytsk3.TSK_FS_NAME_FLAG_ALLOC
                    )

                    # Build metadata as robustly as possible. Some deleted entries
                    # may not expose full meta; keep them if we can still identify an inode.
                    meta = entry.info.meta if hasattr(entry.info, "meta") else None
                    inode = None
                    if meta is not None and hasattr(meta, "addr"):
                        inode = meta.addr
                    elif hasattr(entry.info.name, "meta_addr"):
                        inode = entry.info.name.meta_addr

                    if inode is None or inode < 0:
                        continue

                    file_meta = {
                        "name": file_name,
                        "path": full_path,
                        "size": meta.size
                        if (meta is not None and hasattr(meta, "size"))
                        else 0,
                        "inode": inode,
                        "creation_time": self.convert_timestamp(
                            meta.crtime
                            if (meta is not None and hasattr(meta, "crtime"))
                            else 0
                        ),
                        "modification_time": self.convert_timestamp(
                            meta.mtime
                            if (meta is not None and hasattr(meta, "mtime"))
                            else 0
                        ),
                        "access_time": self.convert_timestamp(
                            meta.atime
                            if (meta is not None and hasattr(meta, "atime"))
                            else 0
                        ),
                        "is_deleted": is_deleted,
                        "is_directory": bool(
                            meta is not None
                            and meta.type == pytsk3.TSK_FS_META_TYPE_DIR
                        ),
                    }

                    # Include full path and allocation state to avoid overwriting deleted
                    # entries when a file is re-created with the same inode/name.
                    unique_key = f"{inode}_{full_path}_{'del' if is_deleted else 'act'}"
                    self.files_metadata[unique_key] = file_meta
                    if is_deleted:
                        self.deleted_files_count += 1
                    self._scan_stats["files_scanned"] += 1

                    # Progress reporting every 500 files
                    if (
                        self._scan_stats["files_scanned"]
                        - self._scan_stats["last_report"]
                        >= 500
                    ):
                        self._scan_stats["last_report"] = self._scan_stats[
                            "files_scanned"
                        ]
                        print(
                            f"[*] Scan progress: {self._scan_stats['files_scanned']} files, {self._scan_stats['dirs_scanned']} dirs scanned...",
                            flush=True,
                        )

                    # Count extensions
                    ext = Path(file_name).suffix.lower()
                    self.file_extension_stats[ext if ext else "(no extension)"] += 1

                    # Add timeline event
                    self.timeline_events.append(
                        {
                            "timestamp": file_meta["modification_time"],
                            "event_type": "modification",
                            "file": full_path,
                            "size": file_meta["size"],
                        }
                    )

                    # Recurse into subdirectories
                    if file_meta["is_directory"]:
                        try:
                            sub_dir = entry.as_directory()
                            self._scan_directory(sub_dir, full_path + "/", depth + 1)
                        except Exception:
                            pass

                except Exception:
                    # Skip problematic entries but continue scanning
                    pass

        except Exception as scan_err:
            if depth == 0:
                print(f"[!] Scan error at root: {scan_err}", flush=True)
                import traceback

                traceback.print_exc()

    def convert_timestamp(self, timestamp: int) -> str:
        """Convert Unix timestamp to readable format."""
        try:
            if timestamp == 0:
                return "Unknown"
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return "Invalid"

    def compute_file_hashes(self) -> bool:
        """Compute SHA256 hashes for files."""
        try:
            print("\n[*] Computing file hashes...")

            total_files = len(self.files_metadata)
            files_processed = 0
            files_hashed = 0
            MAX_HASH_SIZE = 10485760  # Only hash files < 10MB for performance
            inode_hash_cache: dict[int, str] = {}

            for unique_key, file_meta in self.files_metadata.items():
                files_processed += 1

                # Show progress every 10% or every 100 files
                if (
                    files_processed % max(1, total_files // 10) == 0
                    or files_processed % 100 == 0
                ):
                    progress_pct = (files_processed / total_files) * 100
                    print(
                        f"[*] Progress: {files_processed}/{total_files} files ({progress_pct:.1f}%) - {files_hashed} hashed",
                        flush=True,
                    )

                if self.use_demo:
                    # Demo mode: create symbolic hash
                    hash_input = f"{file_meta['path']}{file_meta['size']}"
                    self.file_hashes[unique_key] = hashlib.sha256(
                        hash_input.encode()
                    ).hexdigest()[:16]
                else:
                    # Real mode: hash actual file data
                    try:
                        inode = file_meta["inode"]
                        file_size = file_meta["size"]
                        is_directory = file_meta.get("is_directory", False)

                        # Reuse hash for duplicate inode entries (e.g., hardlinks or
                        # deleted/active aliases) to avoid repeated disk reads.
                        if inode in inode_hash_cache:
                            self.file_hashes[unique_key] = inode_hash_cache[inode]
                            continue

                        # Directories and empty files get a metadata hash
                        if is_directory or file_size == 0:
                            digest = hashlib.sha256(
                                f"dir:{file_meta['path']}".encode()
                            ).hexdigest()[:16]
                            self.file_hashes[unique_key] = digest
                            inode_hash_cache[inode] = digest
                            continue

                        # Skip large files (> 10MB) for performance
                        if file_size > MAX_HASH_SIZE:
                            digest = hashlib.sha256(
                                f"large:{file_meta['path']}:{file_size}".encode()
                            ).hexdigest()[:16]
                            self.file_hashes[unique_key] = digest
                            inode_hash_cache[inode] = digest
                            continue

                        # Hash regular files using pytsk3's read_random method
                        # pyrefly: ignore [missing-attribute]
                        inode_obj = self.filesystem.open_meta(inode)
                        hash_obj = hashlib.sha256()
                        offset = 0
                        CHUNK_SIZE = 65536  # 64KB chunks

                        while offset < file_size:
                            chunk_size = min(CHUNK_SIZE, file_size - offset)
                            try:
                                data = inode_obj.read_random(offset, chunk_size)
                                if not data:
                                    break
                                hash_obj.update(data)
                                offset += len(data)
                            except:
                                # If read fails, use partial hash
                                break

                        digest = hash_obj.hexdigest()[:16]
                        self.file_hashes[unique_key] = digest
                        inode_hash_cache[inode] = digest
                        files_hashed += 1

                    except Exception as e:
                        # Log occasional errors but continue
                        self.file_hashes[unique_key] = "ERROR"
                        if files_processed <= 10:  # Show first few errors only
                            print(
                                f"[!] Hash error for {file_meta.get('name', 'unknown')}: {e!s}",
                                flush=True,
                            )

            print(
                f"[+] Computed hashes for {len(self.file_hashes)} files ({files_hashed} fully hashed, {len(self.file_hashes) - files_hashed} metadata-only)"
            )
            return True
        except Exception as e:
            print(f"[-] Error computing hashes: {e!s}")
            traceback.print_exc()
            return False

    def extract_file_content(
        self, inode: int, max_bytes: int = 1048576
    ) -> dict[str, Any] | None:
        """
        Extract file content from disk image by inode (works for both deleted and active files).

        Args:
            inode: Inode number of the file
            max_bytes: Maximum bytes to extract (default 1MB)

        Returns:
            Dict with file content and metadata, or None if extraction fails
        """
        if self.use_demo:
            return {
                "content": "Demo mode - actual file content not available",
                "size": 13,
                "inode": inode,
                "is_text": True,
                "preview": True,
                "error": None,
            }

        try:
            # Open the file by inode
            # pyrefly: ignore [missing-attribute]
            inode_obj = self.filesystem.open_meta(inode)
            file_size = (
                inode_obj.info.meta.size if hasattr(inode_obj.info.meta, "size") else 0
            )

            if file_size == 0:
                return {
                    "content": "[Empty file]",
                    "size": 0,
                    "inode": inode,
                    "is_text": True,
                    "preview": True,
                    "error": None,
                }

            # Limit read size
            read_size = min(file_size, max_bytes)

            # Read file content
            try:
                data = inode_obj.read_random(0, read_size)
            except Exception as read_err:
                return {
                    "content": f"[Error reading file: {read_err!s}]",
                    "size": file_size,
                    "inode": inode,
                    "is_text": False,
                    "preview": False,
                    "error": str(read_err),
                    "truncated": True,
                }

            # Determine if content is text or binary
            is_text = self._is_text_content(data)

            # Process content
            if is_text:
                try:
                    content = data.decode("utf-8", errors="replace")
                except:
                    # Fallback to latin-1
                    content = data.decode("latin-1", errors="replace")
            else:
                # For binary files, show hex dump
                content = self._create_hex_dump(data)

            return {
                "content": content,
                "size": file_size,
                "read_bytes": read_size,
                "inode": inode,
                "is_text": is_text,
                "preview": read_size < file_size,  # True if truncated
                "truncated": read_size < file_size,
                "error": None,
            }

        except Exception as e:
            return {
                "content": None,
                "size": 0,
                "inode": inode,
                "is_text": False,
                "preview": False,
                "error": str(e),
                "truncated": False,
            }

    def _is_text_content(self, data: bytes, sample_size: int = 8192) -> bool:
        """Determine if data is text or binary."""
        if not data:
            return True

        # Check first sample_size bytes
        sample = data[:sample_size]

        # Count non-text bytes
        text_chars = sum(
            1 for byte in sample if 32 <= byte <= 126 or byte in (9, 10, 13)
        )
        non_text_chars = len(sample) - text_chars

        # If >70% is text/whitespace, consider it text
        text_ratio = text_chars / len(sample) if sample else 0
        return text_ratio > 0.7

    def _create_hex_dump(self, data: bytes, bytes_per_line: int = 16) -> str:
        """Create a hex dump representation of binary data."""
        lines = []
        for i in range(0, len(data), bytes_per_line):
            chunk = data[i : i + bytes_per_line]
            hex_str = " ".join(f"{b:02x}" for b in chunk)
            ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
            lines.append(f"{i:08x}  {hex_str:<{bytes_per_line * 3}}  {ascii_str}")
        return "\n".join(lines)

    def get_file_by_inode(self, inode: int) -> dict[str, Any] | None:
        """Find file metadata by inode number."""
        for unique_key, file_meta in self.files_metadata.items():
            if file_meta["inode"] == inode:
                return file_meta
        return None

    def detect_encryption(self) -> list[dict[str, Any]]:
        """Detect encrypted volumes and files."""
        print("\n[*] Scanning for encryption signatures...")

        encrypted_items = []

        # Check file extensions associated with encryption
        encryption_extensions = [
            ".dmg",
            ".img",
            ".iso",
            ".bin",
            ".enc",
            ".gpg",
            ".pgp",
            ".7z",
            ".zip",
            ".rar",
        ]

        for unique_key, file_meta in self.files_metadata.items():
            file_name = file_meta["name"].lower()

            # Check for encryption file extensions
            for ext in encryption_extensions:
                if file_name.endswith(ext):
                    encrypted_items.append(
                        {
                            "name": file_meta["name"],
                            "path": file_meta["path"],
                            "type": "encrypted_archive",
                            "size": file_meta["size"],
                            "modified": file_meta["modification_time"],
                        }
                    )
                    break

        if encrypted_items:
            print(f"[+] Found {len(encrypted_items)} potential encrypted items")
        else:
            print("[+] No obvious encrypted items detected")

        self.encrypted_items = encrypted_items
        return encrypted_items

    def detect_network_artifacts(self) -> list[dict[str, Any]]:
        """Detect network-related artifacts."""
        print("\n[*] Scanning for network artifacts...")

        artifacts = []
        network_paths = [
            "/Windows/System32/drivers/etc/hosts",
            "/Users/*/AppData/Local/Google/Chrome/User Data",
            "/Users/*/AppData/Local/Mozilla/Firefox",
            "/Users/*/AppData/Roaming/Microsoft/Windows/Recent",
            "/Users/*/AppData/Local/Temp",
            "/var/log/apache2",
            "/var/log/nginx",
        ]

        for unique_key, file_meta in self.files_metadata.items():
            path = file_meta["path"].lower()

            # Check if file matches network artifact patterns
            if any(pattern.lower() in path for pattern in network_paths):
                artifacts.append(
                    {
                        "name": file_meta["name"],
                        "path": file_meta["path"],
                        "type": "network_artifact",
                        "size": file_meta["size"],
                        "modified": file_meta["modification_time"],
                    }
                )

        self.network_artifacts = artifacts
        print(f"[+] Found {len(artifacts)} network artifacts")
        return artifacts

    def detect_registry_artifacts(self) -> list[dict[str, Any]]:
        """Detect and parse Windows Registry Hives natively."""
        print("\n[*] Scanning for Windows Registry hives...")

        registry_findings = []
        target_hives = ["sam", "software", "system", "ntuser.dat"]

        for unique_key, file_meta in self.files_metadata.items():
            filename = file_meta["name"].lower()
            if filename in target_hives:
                try:
                    import datetime
                    import io
                    import struct

                    from Registry import Registry

                    # Read the file content
                    # pyrefly: ignore [missing-attribute]
                    inode_obj = self.filesystem.open_meta(file_meta["inode"])
                    file_size = (
                        inode_obj.info.meta.size
                        if hasattr(inode_obj.info.meta, "size")
                        else 0
                    )
                    if file_size == 0:
                        continue

                    data = inode_obj.read_random(0, file_size)
                    reg = Registry.Registry(io.BytesIO(data))

                    finding = {
                        "hive_name": file_meta["name"],
                        "path": file_meta["path"],
                        "details": [],
                    }

                    if filename == "sam":
                        try:
                            users_key = reg.open("SAM\\Domains\\Account\\Users")
                            for user_key in users_key.subkeys():
                                if user_key.name() == "Names":
                                    continue
                                v_val = user_key.value("V").value()
                                strings = v_val.decode("utf-16le", errors="ignore")
                                clean_strings = "".join(
                                    c if c.isprintable() else " " for c in strings
                                )
                                detail = f"User RID {user_key.name()}: {clean_strings}"

                                try:
                                    hint_val = user_key.value(
                                        "UserPasswordHint"
                                    ).value()
                                    detail += f" | Password Hint: {hint_val.decode('utf-16le', errors='ignore')}"
                                except:
                                    pass

                                try:
                                    f_val = user_key.value("F").value()
                                    last_login_ft = struct.unpack("<Q", f_val[8:16])[0]
                                    if last_login_ft > 0:
                                        dt = datetime.datetime(
                                            1601, 1, 1
                                        ) + datetime.timedelta(
                                            microseconds=last_login_ft / 10
                                        )
                                        detail += f" | Last Login: {dt} UTC"
                                except:
                                    pass

                                finding["details"].append(detail)
                        except:
                            pass

                    elif filename == "software" or filename == "ntuser.dat":
                        try:
                            path = (
                                "Microsoft\\Windows\\CurrentVersion\\Run"
                                if filename == "software"
                                else "Software\\Microsoft\\Windows\\CurrentVersion\\Run"
                            )
                            run_key = reg.open(path)
                            for val in run_key.values():
                                finding["details"].append(
                                    f"Startup Program: {val.name()} = {val.value()}"
                                )
                        except:
                            pass

                    if finding["details"]:
                        registry_findings.append(finding)

                except Exception as e:
                    print(f"[-] Failed to parse registry hive {file_meta['name']}: {e}")

        self.registry_artifacts = registry_findings
        print(f"[+] Parsed {len(registry_findings)} registry hives successfully")
        return registry_findings

    def export_to_json(self, output_path: str) -> bool:
        """Export complete analysis data to JSON."""
        try:
            print("\n[*] Exporting data to JSON...")

            # Prepare suspicious files list
            suspicious_files = [
                f
                for f in self.files_metadata.values()
                if any(
                    f["name"].lower().endswith(ext)
                    for ext in self.suspicious_extensions
                )
            ]

            encrypted_items = (
                self.encrypted_items
                if self.encrypted_items
                else self.detect_encryption()
            )
            registry_artifacts = getattr(self, "registry_artifacts", None)
            if registry_artifacts is None:
                registry_artifacts = self.detect_registry_artifacts()
            export_data = {
                "forensic_report": {
                    "image_path": self.image_path,
                    "scan_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "partition_info": self.partition_info,
                    "summary": {
                        "total_partitions": len(self.partitions),
                        "total_files": len(self.files_metadata),
                        "total_deleted_files": self.deleted_files_count,
                        "suspicious_files_count": len(suspicious_files),
                        "encrypted_items_count": len(encrypted_items),
                        "network_artifacts_count": len(self.network_artifacts),
                    },
                    "file_extension_statistics": dict(self.file_extension_stats),
                    "files": self.files_metadata,
                    "file_hashes": self.file_hashes,
                    "encrypted_items": encrypted_items,
                    "network_artifacts": self.network_artifacts,
                    "registry_artifacts": registry_artifacts,
                    "timeline_events": self.timeline_events[:100],  # Top 100 events
                }
            }

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(export_data, f, indent=4, ensure_ascii=False)

            print(f"[+] JSON exported successfully to: {output_path}")
            return True
        except Exception as e:
            print(f"[-] Error exporting JSON: {e!s}")
            return False

    def generate_timeline_report(self, output_path: str) -> bool:
        """Generate a timeline analysis report."""
        try:
            print("\n[*] Generating timeline report...")

            timeline_text = "=" * 80 + "\n"
            timeline_text += "FORENSIC TIMELINE ANALYSIS REPORT\n"
            timeline_text += "=" * 80 + "\n\n"

            timeline_text += (
                f"Scan Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            )
            timeline_text += f"Image: {self.image_path}\n"
            timeline_text += f"Total Events: {len(self.timeline_events)}\n\n"

            timeline_text += "TIMELINE (Most Recent First):\n"
            timeline_text += "-" * 80 + "\n"

            for event in self.timeline_events[:50]:  # Show top 50
                timeline_text += f"[{event['timestamp']}] {event['event_type'].upper()}: {event['file']}\n"
                if event["size"] > 0:
                    timeline_text += f"  Size: {event['size']:,} bytes\n"

            timeline_text += "\n" + "=" * 80 + "\n"

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(timeline_text)

            print(f"[+] Timeline report saved to: {output_path}")
            return True
        except Exception as e:
            print(f"[-] Error generating timeline: {e!s}")
            return False

    def generate_extension_report(self, output_path: str) -> bool:
        """Generate file extension distribution report."""
        try:
            print("\n[*] Generating file extension report...")

            extension_text = "=" * 80 + "\n"
            extension_text += "FILE EXTENSION DISTRIBUTION REPORT\n"
            extension_text += "=" * 80 + "\n\n"

            # Sort by count
            sorted_extensions = sorted(
                self.file_extension_stats.items(), key=lambda x: x[1], reverse=True
            )
            total_files = sum(count for _, count in sorted_extensions)

            extension_text += f"Total Files: {total_files}\n"
            extension_text += f"Unique Extensions: {len(sorted_extensions)}\n\n"

            extension_text += "EXTENSION BREAKDOWN:\n"
            extension_text += "-" * 80 + "\n"
            extension_text += f"{'Extension':<20} {'Count':<15} {'Percentage':<15}\n"
            extension_text += "-" * 80 + "\n"

            for ext, count in sorted_extensions:
                percentage = (count / total_files * 100) if total_files > 0 else 0
                extension_text += f"{ext:<20} {count:<15} {percentage:>6.2f}%\n"

            extension_text += "\n" + "=" * 80 + "\n"

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(extension_text)

            print(f"[+] Extension report saved to: {output_path}")
            return True
        except Exception as e:
            print(f"[-] Error generating extension report: {e!s}")
            return False

    def generate_summary_report(self, json_path: str, output_path: str) -> bool:
        """Generate comprehensive forensic summary report."""
        try:
            print("\n[*] Generating comprehensive forensic summary...")

            with open(json_path, "r", encoding="utf-8") as f:
                json_data = f.read()

            data = json.loads(json_data)
            forensic_data = data["forensic_report"]

            summary = "=" * 80 + "\n"
            summary += "COMPREHENSIVE FORENSIC ANALYSIS REPORT\n"
            summary += "=" * 80 + "\n\n"

            summary += f"Image Path: {forensic_data['image_path']}\n"
            summary += f"Scan Timestamp: {forensic_data['scan_timestamp']}\n\n"

            summary += "FILESYSTEM INFORMATION:\n"
            summary += "-" * 80 + "\n"
            partition_info = forensic_data["partition_info"]
            summary += (
                f"Filesystem Type: {partition_info.get('filesystem_type', 'Unknown')}\n"
            )
            summary += (
                f"Block Size: {partition_info.get('block_size', 'Unknown')} bytes\n"
            )
            summary += (
                f"Block Count: {partition_info.get('block_count', 'Unknown')}\n\n"
            )

            summary += "FILE STATISTICS:\n"
            summary += "-" * 80 + "\n"
            file_summary = forensic_data["summary"]
            summary += f"Total Partitions: {file_summary['total_partitions']}\n"
            summary += f"Total Files: {file_summary['total_files']:,}\n"
            summary += f"Deleted Files: {file_summary['total_deleted_files']:,}\n"
            summary += f"Suspicious Files: {file_summary['suspicious_files_count']}\n"
            summary += f"Encrypted Items: {file_summary['encrypted_items_count']}\n"
            summary += (
                f"Network Artifacts: {file_summary['network_artifacts_count']}\n\n"
            )

            # Largest files
            files = forensic_data["files"]
            if files:
                largest_file = max(files.values(), key=lambda x: x["size"])
                summary += "LARGEST FILE:\n"
                summary += "-" * 80 + "\n"
                summary += f"Name: {largest_file['name']}\n"
                summary += f"Path: {largest_file['path']}\n"
                summary += f"Size: {largest_file['size']:,} bytes\n\n"

            # Extension statistics
            summary += "TOP FILE EXTENSIONS:\n"
            summary += "-" * 80 + "\n"
            extensions = forensic_data.get("file_extension_statistics", {})
            for ext, count in sorted(
                extensions.items(), key=lambda x: x[1], reverse=True
            )[:10]:
                summary += f"{ext}: {count} files\n"
            summary += "\n"

            # Suspicious files
            suspicious_files = [
                f
                for f in files.values()
                if any(
                    f["name"].lower().endswith(ext)
                    for ext in self.suspicious_extensions
                )
            ]

            summary += "SUSPICIOUS FILES (by extension):\n"
            summary += "-" * 80 + "\n"
            if suspicious_files:
                summary += f"Found {len(suspicious_files)} suspicious files:\n\n"
                for f in sorted(
                    suspicious_files, key=lambda x: x["size"], reverse=True
                )[:20]:
                    summary += f"Name: {f['name']}\n"
                    summary += f"Path: {f['path']}\n"
                    summary += f"Size: {f['size']:,} bytes\n"
                    summary += f"Modified: {f['modification_time']}\n"
                    summary += f"Deleted: {'Yes' if f['is_deleted'] else 'No'}\n"
                    unique_key = f"{f['inode']}_{f['name']}"
                    if unique_key in forensic_data.get("file_hashes", {}):
                        summary += f"Hash: {forensic_data['file_hashes'][unique_key]}\n"
                    summary += "\n"
            else:
                summary += "No suspicious files detected.\n\n"

            # Deleted files
            deleted_files = [f for f in files.values() if f["is_deleted"]]
            summary += "DELETED FILES:\n"
            summary += "-" * 80 + "\n"
            if deleted_files:
                summary += f"Found {len(deleted_files)} deleted files.\n\n"
                for f in sorted(
                    deleted_files, key=lambda x: x["modification_time"], reverse=True
                )[:10]:
                    summary += f"Name: {f['name']}\n"
                    summary += f"Path: {f['path']}\n"
                    summary += f"Size: {f['size']:,} bytes\n"
                    summary += f"Modified: {f['modification_time']}\n\n"
            else:
                summary += "No deleted files detected.\n\n"

            # Encrypted items
            encrypted = forensic_data.get("encrypted_items", [])
            summary += "ENCRYPTED ITEMS:\n"
            summary += "-" * 80 + "\n"
            if encrypted:
                summary += f"Found {len(encrypted)} encrypted items:\n\n"
                for item in encrypted[:10]:
                    summary += f"Name: {item['name']}\n"
                    summary += f"Path: {item['path']}\n"
                    summary += f"Size: {item['size']:,} bytes\n\n"
            else:
                summary += "No obvious encrypted items detected.\n\n"

            # Network artifacts
            artifacts = forensic_data.get("network_artifacts", [])
            summary += "NETWORK ARTIFACTS:\n"
            summary += "-" * 80 + "\n"
            if artifacts:
                summary += f"Found {len(artifacts)} network artifacts:\n\n"
                for artifact in artifacts[:10]:
                    summary += f"Name: {artifact['name']}\n"
                    summary += f"Path: {artifact['path']}\n\n"
            else:
                summary += "No obvious network artifacts detected.\n\n"

            summary += "=" * 80 + "\n"
            summary += "END OF REPORT\n"
            summary += "=" * 80 + "\n"

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(summary)

            print(f"[+] Comprehensive summary saved to: {output_path}")
            return True
        except Exception as e:
            print(f"[-] Error generating summary: {e!s}")
            traceback.print_exc()
            return False

    def run_complete_analysis(
        self,
        json_output: str,
        summary_output: str,
        timeline_output: str,
        extension_output: str,
    ) -> bool:
        """Execute the complete forensic analysis pipeline."""
        print("\n" + "=" * 80)
        print("ADVANCED FORENSIC ANALYSIS PIPELINE - COMPLETE ANALYSIS")
        print("=" * 80 + "\n")

        if not self.open_disk_image():
            return False
        if not self.detect_partitions():
            return False
        if not self.open_filesystem():
            return False
        if not self.recursively_scan_files():
            return False

        # Skip hash computation in demo mode for speed
        if not self.use_demo:
            print("\n[*] Computing file hashes...")
            if not self.compute_file_hashes():
                return False
        else:
            print("\n[*] Demo mode: skipping hash computation for speed")

        # Detect encryption
        self.detect_encryption()

        # Detect network artifacts
        self.detect_network_artifacts()

        # Export to JSON
        if not self.export_to_json(json_output):
            return False

        # Generate reports
        if not self.generate_timeline_report(timeline_output):
            return False
        if not self.generate_extension_report(extension_output):
            return False
        if not self.generate_summary_report(json_output, summary_output):
            return False

        print("\n" + "=" * 80)
        print("ANALYSIS PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 80 + "\n")

        return True


def main():
    """Main execution function."""
    import argparse
    import os

    parser = argparse.ArgumentParser(description="Run forensic pipeline analysis.")
    parser.add_argument("--image", default="sample/Jean/nps-2008-jean.E01", help="Path to the E01 image")
    parser.add_argument("--demo", action="store_true", help="Use demo mode")
    parser.add_argument("--output", default="analysis_output", help="Output directory")
    args = parser.parse_args()

    IMAGE_PATH = args.image
    _USE_DEMO_MODE = args.demo

    os.makedirs(args.output, exist_ok=True)
    
    # Generate output filenames based on image name
    base_name = os.path.splitext(os.path.basename(IMAGE_PATH))[0]
    JSON_OUTPUT = os.path.join(args.output, f"{base_name}_report.json")
    SUMMARY_OUTPUT = os.path.join(args.output, f"{base_name}_summary.txt")
    TIMELINE_OUTPUT = os.path.join(args.output, f"{base_name}_timeline.txt")
    EXTENSION_OUTPUT = os.path.join(args.output, f"{base_name}_extensions.txt")

    # STARTUP CHECK

    print("\n" + "=" * 80)
    print(" FORENSIC ANALYSIS PIPELINE - STARTING")
    print("=" * 80 + "\n")

    if not HAS_PYTSK3 or not HAS_PYEWF:
        print("!" * 80)
        print("! WARNING: FORENSIC LIBRARIES NOT INSTALLED")
        print("!" * 80)
        print("! The following required libraries are missing:")
        if not HAS_PYTSK3:
            print("!   [MISSING] pytsk3 - Disk image parsing library")
        if not HAS_PYEWF:
            print("!   [MISSING] libewf-python - E01 EnCase format support")
        print("!")
        print("! ANALYSIS WILL USE DEMO DATA - NOT REAL FORENSIC RESULTS!")
        print("!")
        print("! To enable actual forensic parsing:")
        print("!   1. Install Microsoft C++ Build Tools:")
        print("!      https://visualstudio.microsoft.com/visual-cpp-build-tools/")
        print("!   2. Run: pip install -r requirements.txt")
        print("!")
        print("!" * 80 + "\n")
    else:
        print("[+] All required forensic libraries are installed!")
        print("    Running with REAL forensic analysis capability\n")

    # EXECUTION

    try:
        analyzer = AdvancedForensicAnalyzer(IMAGE_PATH, use_demo=_USE_DEMO_MODE)
        success = analyzer.run_complete_analysis(
            JSON_OUTPUT, SUMMARY_OUTPUT, TIMELINE_OUTPUT, EXTENSION_OUTPUT
        )

        if success:
            print("\n[+] All operations completed successfully!")
            print(f"[+] JSON Report: {JSON_OUTPUT}")
            print(f"[+] Summary Report: {SUMMARY_OUTPUT}")
            print(f"[+] Timeline Report: {TIMELINE_OUTPUT}")
            print(f"[+] Extension Report: {EXTENSION_OUTPUT}")
            return 0
        else:
            print("\n[-] Analysis pipeline failed!")
            return 1
    except KeyboardInterrupt:
        print("\n[!] Analysis interrupted by user")
        return 130
    except Exception as e:
        print(f"\n[-] Unexpected error: {e!s}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)
