import threading
import sounddevice as sd
import numpy as np

SR = 44100
BLOCK = 512

class LoopPedal:
    def __init__(self):
        self.recording = False
        self.playing = False

        self.record_buffer = []
        self.audio = None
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
            if self.playing and self.audio is not None:
                remaining = frames
                output_position = 0

                while remaining > 0:
                    available = len(self.audio) - self.playhead
                    amount = min(remaining, available)

                    outdata[output_position:output_position + amount] = (
                        self.audio[self.playhead:self.playhead + amount]
                    )

                    self.playhead += amount
                    output_position += amount
                    remaining -= amount

                    # Restart the loop
                    if self.playhead >= len(self.audio):
                        self.playhead = 0

            else:
                outdata.fill(0)

    def record(self):
        with self.lock:
            self.record_buffer = []
            self.recording = True
            self.playing = False

        print("Recording... Press Enter to stop.")

    def stop_recording(self):
        with self.lock:
            self.recording = False

            if self.record_buffer:
                self.audio = np.concatenate(self.record_buffer, axis=0)

            self.playhead = 0
            self.playing = True

        print("Recording complete. Looping audio!")

    def stop_playing(self):
        with self.lock:
            self.playing = False
            self.recording = False

        print("Playback stopped.")


pedal = LoopPedal()

# Keep the audio stream running
with sd.Stream(
    samplerate=SR,
    blocksize=BLOCK,
    channels=1,
    callback=pedal.audio_callback
):
    print("Press Enter to record.")
    print("Press Enter again to stop recording and loop.")
    print("Press q to quit.")

    while True:
        user_input = input()

        if user_input == "":
            if not pedal.recording and not pedal.playing:
                pedal.record()
            elif pedal.recording:
                pedal.stop_recording()

        elif user_input == "q":
            pedal.stop_playing()
            break