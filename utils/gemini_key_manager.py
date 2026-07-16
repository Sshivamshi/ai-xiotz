import time
from google.api_core.exceptions import ResourceExhausted


class GeminiKeyManager:
    def __init__(self, primary_key, key_pool):
        self.keys = [primary_key] + list(key_pool or [])
        self.keys = list(dict.fromkeys([k for k in self.keys if k]))
        self.index = 0
        self.failed_keys = {}

    def _should_retry(self, error):
        if isinstance(error, ResourceExhausted):
            return True

        err = str(error).lower()
        retry_errors = [
            "429",
            "quota",
            "rate",
            "resource_exhausted",
            "exceeded",
            "too many requests"
        ]
        return any(r in err for r in retry_errors)

    def get_next_key(self):
        if not self.keys:
            raise RuntimeError("No API keys configured.")

        for _ in range(len(self.keys)):
            key = self.keys[self.index]
            self.index = (self.index + 1) % len(self.keys)

            # Skip temporarily blocked keys
            blocked_until = self.failed_keys.get(key)
            if blocked_until and time.time() < blocked_until:
                continue

            return key

        raise RuntimeError("All API keys are temporarily blocked.")

    def mark_failed(self, key, cooldown=60):
        # Temporarily block key for cooldown seconds
        self.failed_keys[key] = time.time() + cooldown
