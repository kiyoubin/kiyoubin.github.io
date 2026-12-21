#!/usr/bin/env python3
"""SOA discovery demo: SOME/IP-style registry with TTL and version matching."""
import time
from dataclasses import dataclass, field

@dataclass
class Instance:
    service: str; version: int; endpoint: str; ttl: float; offered_at: float = field(default_factory=time.time)

class Registry:
    def __init__(self): self.instances = []
    def offer(self, inst): self.instances.append(inst)
    def find(self, service, min_version=1):
        now = time.time()
        self.instances = [i for i in self.instances if now - i.offered_at < i.ttl]
        return [i for i in self.instances
                if i.service == service and i.version >= min_version]

if __name__ == "__main__":
    reg = Registry()
    reg.offer(Instance("MediaPlayer", 2, "10.0.0.5:30500", ttl=60))
    reg.offer(Instance("MediaPlayer", 1, "10.0.0.6:30500", ttl=60))
    reg.offer(Instance("NaviEngine", 3, "10.0.0.7:30501", ttl=0.01))  # will expire
    reg.offer(Instance("VoiceAssistant", 2, "10.0.0.8:30502", ttl=60))
    time.sleep(0.05)
    for svc, ver in [("MediaPlayer", 2), ("NaviEngine", 1), ("VoiceAssistant", 1)]:
        found = reg.find(svc, ver)
        print(f"FindService {svc} v>={ver}:",
              [f"{i.endpoint} (v{i.version})" for i in found] or "none (expired/filtered)")
