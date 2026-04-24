# lab1_vector.py
import threading, queue, time, random

class VectorClock:
    def __init__(self, pid, all_pids):
        self.pid = pid
        self.clock = {p: 0 for p in all_pids}

    def tick(self):
        self.clock[self.pid] += 1
        return dict(self.clock)

    def send(self):
        self.clock[self.pid] += 1
        return dict(self.clock)

    def receive(self, remote_ts):
        for p in self.clock:
            self.clock[p] = max(self.clock[p], remote_ts.get(p, 0))
        self.clock[self.pid] += 1
        return dict(self.clock)

class Process(threading.Thread):
    def __init__(self, pid, peers, all_pids):
        super().__init__(daemon=True)
        self.pid = pid
        self.vc = VectorClock(pid, all_pids) 
        self.inbox = queue.Queue()
        self.peers = peers 
    
    def send(self, target_pid, message):
        ts = self.vc.send() 
        print(f" [{self.pid}|t={ts}] SEND '{message}' → {target_pid}")
        self.peers[target_pid].inbox.put((ts, self.pid, message))
    
    def receive(self):
        ts, sender, msg = self.inbox.get()
        self.vc.receive(ts) 
        print(f" [{self.pid}|t={self.vc.clock}] RECV '{msg}' ← {sender}")
    
    def local_event(self, name):
        ts = self.vc.tick()
        print(f" [{self.pid}|t={ts}] EVENT '{name}'")

    def run(self):
        time.sleep(random.uniform(0, 0.2))
        if self.pid == "P1":
            self.local_event("start")
            self.send("P2", "hello")
            self.receive() # will get from P2
        elif self.pid == "P2":
            self.receive() # dari P1
            self.local_event("process")
            self.send("P1", "ack")
            self.send("P3", "data")
        elif self.pid == "P3":
            self.receive() # dari P2
            self.local_event("done")

processes = {}
all_pids = ["P1", "P2", "P3"]

for pid in all_pids:
    processes[pid] = Process(pid, processes, all_pids)

print("=== Jalankan simulasi Vector Clock ===")
for p in processes.values(): p.start()
for p in processes.values(): p.join(timeout=3)
print("=== Selesai ===")