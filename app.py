## Creating Mock Loop Pedal, no sound at first
import threading
import time

BPM = 120
interval = 60 / BPM  # Calculate the interval between beats in seconds
next_beat = time.perf_counter()
class LoopPedal:
    def __init__(self):
        self.active = False
        self.recording = False
        self.playing = False
        self.current_track = None
        self.tracks = []
        self.record_start = None
        self.stop_event = threading.Event()
        self.thread = None

    def new_track(self):
        self.current_track = Track()
        self.active = True
        self.record()
        self.record_start = time.perf_counter()
        print("New track created.")
        # note down how long the first layer is

    def stop_recording(self):
        self.recording = False
        if self.current_track:
            elapsed = time.perf_counter() - self.record_start
            self.current_track.add_layer(elapsed)
            # note down how long the layer is 
        print("Layer " + str(len(self.current_track.layers)) + " recorded and added to track.")
        if not self.playing:
            self.start_playback()

    def record(self):
        self.recording = True
        self.record_start = time.perf_counter()
        print("Recording Track " + str(len(self.tracks) + 1) + " Layer " + str(len(self.current_track.layers) + 1))

    def start_playback(self):
        self.playing = True
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._loop_worker, daemon=True)
        self.thread.start()
    
    def _loop_worker(self):
        track = self.current_track
        next_restart = time.perf_counter()
        n = 0
        while not self.stop_event.is_set():
            n += 1
            print(f"  [loop {n}: playing {len(track.layers)} layer(s)]")
            next_restart += track.length  # fixed schedule, so no drift
            self.stop_event.wait(max(0, next_restart - time.perf_counter()))

    
    def stop_playing(self):
        if not self.active:
            return
        self.stop_event.set()  # wakes the worker immediately
        if self.thread:
            self.thread.join()
        self.recording = False
        self.playing = False
        self.active = False
        if self.current_track.layers:
            self.tracks.append(self.current_track)
        self.current_track = None
        print("Stopped playing and saved track.")
        
class Track:
    def __init__(self):
        self.layers = []
        self.length = None

    def add_layer(self, duration):
        if self.length is None:
            self.length = duration
        self.layers.append(Layer(len(self.layers) + 1, duration))

class Layer:
    def __init__(self, index, duration):
        self.index = index
        self.duration = duration
        # Additional properties for the layer can be added here


pedal = LoopPedal()
running = True
tracks = []

while running:
    user_input = input()
    if user_input == "":
        if not pedal.active:
            pedal.new_track()
        elif pedal.recording:
            pedal.stop_recording()
        elif not pedal.recording:
            pedal.record()
    if user_input == "q":
        pedal.stop_playing()
        running = False


