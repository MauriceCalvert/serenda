# lawcheck: vendored
import random, numpy as np, torch

def seed42(seed: int = 42):
    random.seed(seed)  # Python random
    np.random.seed(seed)  # NumPy random
    torch.manual_seed(seed)  # CPU RNG
    torch.cuda.manual_seed_all(seed)  # All CUDA devices
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
