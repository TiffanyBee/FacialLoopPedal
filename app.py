## Creating Mock Loop Pedal, no sound at first
import threading
import time
import numpy as np
import sounddevice as sd


SR = 44100
BLOCK  = 512

class LoopPedal:
    def __init__(self):
        self.active = False
        self.recording = False
        self.playing = False

        self.current_track = None
        self.tracks = []
        self.record_start = None

        self.record_buffer = []
        # self.audio = None
        self.playhead = 0
        self.lock = threading.Lock()

    def audio_callback(self, indata, outdata, frames, time_info, status):
            if status:
                print(status)
    
            with self.lock:
    
                # RECORD AUDIO
                if self.recording:
                    self.record_buffer.append(indata.copy())
    
                # PLAY AUDIO
                if self.playing and self.current_track.audio is not None:
                    audio = self.current_track.audio
                    remaining = frames
                    output_position = 0
    
                    while remaining > 0:
                        available = len(audio) - self.playhead
                        amount = min(remaining, available)
    
                        outdata[output_position:output_position + amount] = (
                            audio[self.playhead:self.playhead + amount]
                        )
    
                        self.playhead += amount
                        output_position += amount
                        remaining -= amount
    
                        # Restart the loop
                        if self.playhead >= len(audio):
                            self.playhead = 0
    
                else:
                    outdata.fill(0)
    

    def new_track(self):
        self.current_track = Track()
        self.active = True
        self.record()
        self.record_start = time.perf_counter()
        print("New track created.")
        # note down how long the first layer is

    def stop_recording(self):
        with self.lock:
            self.recording = False
            chunks = self.record_buffer.copy()
            self.record_buffer =[]

            if chunks:
                audio = np.concatenate(chunks, axis=0)
                self.current_track.add_layer(audio)
            
            # note down how long the layer is 
        print("Layer " + str(len(self.current_track.layers)) + " recorded and added to track.")
        if not self.playing:
            self.start_playback()

    def record(self):
        with self.lock:
            self.record_buffer = []
            if self.playing:
                self.playhead = 0

        self.recording = True
        # self.record_start = time.perf_counter()
        print("Recording Track " + str(len(self.tracks) + 1) + " Layer " + str(len(self.current_track.layers) + 1))


    def start_playback(self):
        self.playing = True
        pass
        ##self.stop_event.clear()
        ##self.thread = threading.Thread(target=self._loop_worker, daemon=True)
        ##self.thread.start()
    """
    def _loop_worker(self):
        track = self.current_track
        next_restart = time.perf_counter()
        n = 0
        while not self.stop_event.is_set():
            n += 1
            print(f"  [loop {n}: playing {len(track.layers)} layer(s)]")
            next_restart += track.length  # fixed schedule, so no drift 
            self.stop_event.wait(max(0, next_restart - time.perf_counter()))
    """
    
    def stop_playing(self):
        if not self.active:
            return

        self.recording = False
        self.playing = False
        self.active = False
        if self.current_track.layers:
            self.tracks.append(self.current_track)
        self.current_track = None
        self.record_buffer = []
        self.playhead = 0
        print("Stopped playing and saved track.")
        
class Track:
    def __init__(self):
        self.layers = []
        self.length = None
        self.audio = None
        self.record_buffer = [] #temporary chunks for layer 1
        self.playhead = 0 #current sample index in loop

    def add_layer(self, audio):
        if self.audio is None:
            self.audio = audio.copy()
            self.length = len(audio) / SR  # set track length based on first layer

        else:
            loop_length = len(self.audio)

            if len(audio) < loop_length:
                padding = np.zeros(
                    (loop_length - len(audio), audio.shape[1])
                )
                audio = np.concatenate([audio, padding], axis=0)

            else:
                audio = audio[:loop_length]

            self.audio = self.audio + audio

            # Prevent clipping
            self.audio = np.clip(self.audio, -1.0, 1.0)

        self.layers.append(Layer(len(self.layers) + 1, audio))

class Layer:
    def __init__(self, index, audio):
        self.index = index
        self.audio = audio
        # Additional properties for the layer can be added here


pedal = LoopPedal()
running = True
tracks = []


with sd.Stream(
    samplerate=SR,
    blocksize=BLOCK,
    channels=1,
    callback=pedal.audio_callback
):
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


