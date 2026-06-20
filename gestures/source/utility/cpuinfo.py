import platform
import subprocess
import psutil
import shutil
from source.utility.elapsedlogger import ElapsedLogger, get_logger

def run_cmd(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception:
        return ""

def get_gpu_info() -> str:
    result = []
    try:
        smi = subprocess.run([
            "nvidia-smi",
            "--query-gpu=name,memory.total,driver_version",
            "--format=csv,noheader"
        ], capture_output=True, text=True)
        if smi.returncode == 0 and smi.stdout.strip():
            for i, line in enumerate(smi.stdout.strip().splitlines()):
                result.append(f"GPU {i}: {line.strip()}")
            return "\n".join(result)
    except FileNotFoundError:
        pass
    try:
        import torch
        if torch.cuda.is_available():
            for i in range(torch.cuda.device_count()):
                name = torch.cuda.get_device_name(i)
                mem = round(torch.cuda.get_device_properties(i).total_memory / 1e9, 2)
                result.append(f"GPU {i}: {name} ({mem} GB)")
            return "\n".join(result)
    except Exception:
        pass
    return "No GPU detected"
import re

def normalize_whitespace(text: str) -> str:
    text = re.sub(r'[\t\r\n\f\v]', ' ', str(text))
    text = re.sub(r' +', ' ', text)
    return text.strip()

def get_cpu_info() -> list[str]:
    info = {}
    system = platform.system()
    info["platform"] = platform.platform()
    info["architecture"] = platform.machine()
    info["processor"] = platform.processor()
    if system == "Linux":
        info["cpu_model"] = run_cmd(["lscpu"])
        info["meminfo"] = run_cmd(["cat", "/proc/meminfo"])
    elif system == "Windows":
        info["cpu_model"] = run_cmd(["wmic", "cpu", "get", "Name"])
        info["meminfo"] = run_cmd(["wmic", "ComputerSystem", "get", "TotalPhysicalMemory"])
    elif system == "Darwin":
        info["cpu_model"] = run_cmd(["sysctl", "-n", "machdep.cpu.brand_string"])
        info["meminfo"] = run_cmd(["sysctl", "hw.memsize"])
    info["logical_cores"] = psutil.cpu_count(logical=True)
    info["physical_cores"] = psutil.cpu_count(logical=False)
    freq = psutil.cpu_freq()
    if freq:
        info["cpu_freq"] = freq._asdict()
    info["total_ram_gb"] = round(psutil.virtual_memory().total / 1e9, 2)
    disk = shutil.disk_usage("/")
    if disk.total >= 1e15:  # >= 1PB → likely virtualised
        info["disk_total_gb"] = "Unavailable (virtualised)"
        info["disk_used_gb"] = "Unavailable"
    else:
        info["disk_total_gb"] = round(disk.total / 1e9, 2)
        info["disk_used_gb"] = round(disk.used / 1e9, 2)
    info["gpu_info"] = get_gpu_info()
    return [f"{k}: {normalize_whitespace(v)}" for k, v in info.items()]

def log_cpu_info():
    logger: ElapsedLogger = get_logger()
    for l in get_cpu_info():
        logger.debug(l)
