import sys
import time
from source.utility.remaining import remaining, time_remaining
CLEAR_TO_EOL: str = "\x1b[K"

class Progress:

    def __init__(self, max: int | None, text: str = "Processing", every: int=10, first:int | None = None):
        self.max: int | None = max
        self.every: int = every
        self.start: float = time.time()
        self.first = first
        self.last: float = self.start - (every - 1)
        self.text = str(text)
        print(f"{text}...{CLEAR_TO_EOL}", end='', flush=True, file=sys.stderr)

    def done(self, text: str = None):
        if text is None:
            text = f"{self.text} done"
        print(f" {text}{CLEAR_TO_EOL}\n", end='', flush=True, file=sys.stderr)

    def update(
            self,
            processed: int,
            detail: str = "",
            loss_time: list[float]= None,
            loss_value: list[float] = None,
            slope: float = -0.01,
            show_eta: bool = True,
            force: bool = False
    ):
        detail = str(detail)
        now = time.time()
        if now - self.last > self.every:
            elapsed = now - self.start
            if elapsed < 10 and not force:
                return
            rates: str = ""
            eta: str = ""
            shift: int = 0
            if self.first is not None:
                shift = self.first
            rate = (processed - shift) / elapsed  # slices per second
            if rate > 0:
                if (loss_value is not None and loss_time is not None and
                    len(loss_value) > 0 and len(loss_time) > 0):
                    seconds, slope = time_remaining(loss_time, loss_value, slope)
                else:
                    if self.max is None:
                        seconds = 86400
                    else:
                        seconds = (self.max - processed) / rate
                hrs, rem = divmod(int(seconds), 3600)
                mins, secs = divmod(rem, 60)
                if show_eta:
                    eta = f" ETA {hrs:02}:{mins:02}:{secs:02}"
                rates = f" @ {rate * 60:.1f}/min"
            else:
                eta = ""
            max = self.max
            if max is None:
                max = ""
            else:
                max = "/" + str(max)
            print(f'\r{self.text} {processed}{max}{rates}{eta} {detail}{CLEAR_TO_EOL}',
                  end='', flush=True, file=sys.stderr)
            self.last = now
