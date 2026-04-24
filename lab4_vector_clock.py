# lab4_vector_clock.py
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
            self.clock[p] = max(self.clock[p], remote_ts[p])
            self.clock[self.pid] += 1 # increment setelah merge

    def happens_before(self, ts_a, ts_b) -> bool:
        """Return True jika ts_a causally precedes ts_b."""
        leq = all(ts_a[p] <= ts_b[p] for p in ts_a)
        lt = any(ts_a[p] < ts_b[p] for p in ts_a)
        return leq and lt

    def concurrent(self, ts_a, ts_b) -> bool:
        return (not self.happens_before(ts_a, ts_b) and
        not self.happens_before(ts_b, ts_a))

# Demo
pids = ["P1", "P2", "P3"]
vc1 = VectorClock("P1", pids)
vc2 = VectorClock("P2", pids)
vc3 = VectorClock("P3", pids)

ts_a = vc1.send() # P1 sends
vc2.receive(ts_a)
ts_b = vc2.send() # P2 sends after receiving

print("ts_a:", ts_a)
print("ts_b:", ts_b)
print("a → b?", vc1.happens_before(ts_a, ts_b)) # True
print("b → a?", vc1.happens_before(ts_b, ts_a))   # False
print("concurrent?", vc1.concurrent(ts_a, ts_b))    # False (a→b, bukan concurrent)

# Skenario concurrent: P1 dan P3 kirim pesan secara bersamaan ke P2
vc3 = VectorClock("P3", pids)
ts_c = vc3.send()    # P3 kirim tanpa tahu tentang ts_a
print("\nts_a (dari P1):", ts_a)
print("ts_c (dari P3):", ts_c)
print("a → c?", vc1.happens_before(ts_a, ts_c))   # False
print("c → a?", vc1.happens_before(ts_c, ts_a))   # False
print("a || c (concurrent)?", vc1.concurrent(ts_a, ts_c))  # True!

# MODIFIKASI: Skenario Concurrent Murni
ts_lokal_p2 = vc2.tick()
ts_lokal_p3 = vc3.tick()

print("\n--- Skenario Concurrent Baru (Modifikasi) ---")
print("ts_lokal_p2 (dari P2):", ts_lokal_p2)
print("ts_lokal_p3 (dari P3):", ts_lokal_p3)
print("Apakah ts_lokal_p2 || ts_lokal_p3 (concurrent)?", vc1.concurrent(ts_lokal_p2, ts_lokal_p3))

# lab4_vector_clock.py
class VectorClock:
    def __init__(self, pid, all_pids):
        self.pid = pid
        # Inisialisasi clock [P1, P2, P3] menjadi 0
        self.clock = {p: 0 for p in all_pids}

    def tick(self):
        self.clock[self.pid] += 1
        return dict(self.clock)

    def send(self):
        self.clock[self.pid] += 1
        return dict(self.clock)

    def receive(self, remote_ts):
        # Update nilai maksimal untuk setiap proses
        for p in self.clock:
            self.clock[p] = max(self.clock[p], remote_ts[p])
        # Increment clock diri sendiri setelah menerima pesan
        self.clock[self.pid] += 1 

    def happens_before(self, ts_a, ts_b) -> bool:
        """Return True jika ts_a causally precedes ts_b."""
        leq = all(ts_a[p] <= ts_b[p] for p in ts_a)
        lt = any(ts_a[p] < ts_b[p] for p in ts_a)
        return leq and lt

    def concurrent(self, ts_a, ts_b) -> bool:
        # Jika A tidak mendahului B, dan B tidak mendahului A, berarti Concurrent
        return (not self.happens_before(ts_a, ts_b) and
                not self.happens_before(ts_b, ts_a))

# MODIFIKASI: P2 dan P3 kirim ke P1 bersamaan
pids = ["P1", "P2", "P3"]
vc1 = VectorClock("P1", pids)
vc2 = VectorClock("P2", pids)
vc3 = VectorClock("P3", pids)

print("\n--- P2 dan P3 kirim ke P1 bersamaan ---")
print("P1:", dict(vc1.clock))
print("P2:", dict(vc2.clock))
print("P3:", dict(vc3.clock), "\n")

print("--- Event Terjadi ---")
ts_p2_send = vc2.send()
print("1. P2 mengirim pesan ke P1. Timestamp P2:", ts_p2_send)

ts_p3_send = vc3.send()
print("2. P3 mengirim pesan ke P1. Timestamp P3:", ts_p3_send)

print("\n--- Analisis Concurrency ---")
is_concurrent = vc1.concurrent(ts_p2_send, ts_p3_send)
print(f"Apakah event kirim P2 dan P3 concurrent? {is_concurrent}")

print("\n--- P1 Menerima Pesan ---")
vc1.receive(ts_p2_send)
print("3. P1 menerima pesan P2. Status P1:", dict(vc1.clock))

vc1.receive(ts_p3_send)
print("4. P1 menerima pesan P3. Status P1:", dict(vc1.clock))