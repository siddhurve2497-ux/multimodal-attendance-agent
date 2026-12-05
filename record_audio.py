
import sounddevice as sd
import soundfile as sf

duration = 10
sample_rate = 44100

print("Recording started...")
print("Speak for 10 seconds!")

recording = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=1
)

sd.wait()

sf.write("classroom_audio.wav", recording, sample_rate)

print("Recording completed!")
print("WAV file saved successfully.")
