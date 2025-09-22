import librosa
import soundfile as sf

# Load audio file
y, sr = librosa.load('Prova_Genta 441.wav', sr=None)
print(sr)

# Resample audio to 48000 Hz
y_resampled = librosa.resample(y, orig_sr=sr, target_sr=48000)


# Save resampled audio to output file
sf.write('file.wav', y_resampled, samplerate=48000)

