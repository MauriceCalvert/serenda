import GPUtil
import psutil
from source.utility.elapsedlogger import ElapsedLogger, get_logger

def gpu_usage():
    try:
        gpus = GPUtil.getGPUs()
        for gpu in gpus:
            print(f"\nGPU {gpu.name}")
            print(f"  Load {gpu.load * 100:.2f}%")
            print(f"  Free Memory {gpu.memoryFree:.2f} MB")
            print(f"  Used Memory {gpu.memoryUsed:.2f} MB")
            print(f"  Total Memory {gpu.memoryTotal:.2f} MB")
            print(f"  Temperature {gpu.temperature} °C")
        print(f"CPU Usage {psutil.cpu_percent()}%")
        print(f"Memory Usage {psutil.virtual_memory().percent}%")
    except Exception as e:
        print(f"GPU monitoring failed: {e}")

def log_gpu_usage() -> None:
    logger: ElapsedLogger = get_logger()
    try:
        gpus = GPUtil.getGPUs()
        for gpu in gpus:
            logger.info(f"GPU {gpu.name} Load {gpu.load * 100:.2f}% "
                       f"Memory {gpu.memoryUsed:.0f}/{gpu.memoryTotal:.0f} MB "
                       f"Temp {gpu.temperature}°C")
        logger.info(f"CPU {psutil.cpu_percent()}% Memory {psutil.virtual_memory().percent}%")
    except Exception as e:
        logger.warning(f"GPU monitoring failed: {e}")
