from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor


class ThreadPoolJobRunner:
    def __init__(self, max_workers: int = 4):
        self._executor = ThreadPoolExecutor(max_workers=max_workers)

    def submit(self, func: Callable, *args: object) -> None:
        future = self._executor.submit(func, *args)
        future.add_done_callback(self._log_if_failed)

    def shutdown(self, wait: bool = True) -> None:
        self._executor.shutdown(wait=wait)

    def _log_if_failed(self, future: Future) -> None:
        error = future.exception()
        if error is not None:
            print(f"[Error] Background job failed: {error!r}")
