import numpy as np
import os
import soundfile as sf
from scipy.signal import butter, lfilter
from pydub import AudioSegment
import pydub
import subprocess
import io
import librosa




# Low cut filter algorithm
def four_pole_lowcut_filter(signal, fs, cutoff_freq, order=4):
    # Compute Nyquist frequency
    nyq = 0.5 * fs

    # Compute normalized cutoff frequency
    normal_cutoff = cutoff_freq / nyq

    # Design the filter coefficients using Butterworth filter
    # Note: We are using 'high' filter type to create a high-pass filter
    b, a = butter(order, normal_cutoff, btype='high', analog=False)

    # Apply the filter to the signal using linear filtering
    filtered_signal = lfilter(b, a, signal)

    # Return the filtered signal
    return filtered_signal

# def generate_compand_points(threshold, ratio):
#     """Generates the points parameter for the compand filter."""
#     points = f"{threshold}/{threshold}"
#     for i in range(1, 6):
#         input_level = threshold + i * (0 - threshold) / 5
#         output_level = threshold + i * (0 - threshold) / (ratio * 5)
#         points += f"|{input_level}/{output_level}"
#     return points

def compand_points(threshold, ratio):
    # Calculate the points for the compand filter
    value1 = threshold
    value2 = int(threshold * 0.75)
    value3 = int(threshold * 0.50)
    points = f'points=-60/-60|{threshold}/{(threshold/ratio):.1f}|{value2}/{(value2/ratio):.1f}|{value3}/{(value3/ratio):.1f}|0/-5|20/-5'
    return points



def compress_ffmpeg(audio, ratio=3, attack=0.4, release=160, threshold=-40, cut_freq=70, bitrate=256, target_samplerate=32000, channels=1):
    # Get file extension
    file_name = os.path.basename(audio)
    file = os.path.splitext(file_name)
    extension = file[1]

    # Check if it is a wav file
    print("+++++ COMPRESS - DSP PRINTINGS: +++++")
    print(extension, file[0])

    # Load the audio file
    signal, sr = sf.read(audio)
    print(sr)

    # Check if the sampling rate is not equal to 48000 hz
    # if sr != target_samplerate:
    #     # Resample audio to target sample rate
    #     signal = librosa.resample(signal, orig_sr=sr, target_sr=target_samplerate)
    #     sr = target_samplerate
    #     print(f"Resampled audio to {sr} Hz")

    # Check if the signal is stereo and convert to mono if necessary
    if signal.ndim > 1 and signal.shape[1] > 1:
        # Signal is stereo, convert to mono
        mono_signal = np.mean(signal, axis=1)
        signal = mono_signal

    print('Before compression')
    
    if channels == 1:
    # Run ffmpeg command to apply compression and create a mono file
        command = [
        "ffmpeg",
        "-i", audio,
        "-filter_complex",
        f"[0:a] highpass=f={cut_freq},compand=attacks={attack/1000}:{compand_points(threshold, ratio)}:gain=5,dynaudnorm=peak={1}:f=1500:g=7, volume=volume=-3dB",
        # f"[0:a] highpass=f={cut_freq},compand=attacks={attack/1000}:points={generate_compand_points(threshold, ratio)}:gain=5,dynaudnorm=peak={1}:f=1500:g=7",
        # f"compand=attacks={attack/1000}:points=-60/-900|-45/-15|-27/-9|0/-7|20/-7:gain=5",
        "-ac", "1",
        "-ar", f"{target_samplerate}",
        "-b:a", f"{bitrate}k",
        f"{file[0]}-p.mp3"]

    elif channels == 2:
    # Run ffmpeg command to apply compression
        command = [
        "ffmpeg",
        "-i", audio,
        "-filter_complex",
        f"[0:a] highpass=f={cut_freq},compand=attacks={attack/1000}:{compand_points(threshold, ratio)}:gain=5,dynaudnorm=peak={1}:f=1500:g=7",
        # f"[0:a] highpass=f={cut_freq},compand=attacks={attack/1000}:points={generate_compand_points(threshold, ratio)}:gain=5,dynaudnorm=peak={1}:f=1500:g=7",
        # f"compand=attacks={attack/1000}:points=-60/-900|-45/-15|-27/-9|0/-7|20/-7:gain=5",
        "-ar", f"{target_samplerate}",
        "-b:a", f"{bitrate}k",
        f"{file[0]}-p.mp3"]

    
    # f"compand=attacks={attack/1000}:points=-60/-900|-45/-15|-27/-9|0/-7|20/-7:gain=5",
    

    # command = ['ffmpeg', '-i', audio, '-af', f'compand=attacks={attack}:decays={release}:points=-{treshold}/{ratio}|-90/-90|-70/-70|-30/-10|0/{0}:soft-knee=6dB', '-y', '-vn', '-ar', f'{target_samplerate}', '-ac', '1', '-acodec', 'libmp3lame', '-b:a', f'{bitrate}k', f'{file[0]}-p.mp3']
    subprocess.run(command, check=True)

    # Load the compressed audio file
    output_path = f"{file[0]}-p.mp3"
    compressed_signal, sr = sf.read(output_path)

    # Apply the filtering
    filtered_signal = four_pole_lowcut_filter(compressed_signal, sr, cutoff_freq=cut_freq)

    print('After compression')

    # Normalize the filtered signal to 0dBFS
    filtered_signal /= np.max(np.abs(filtered_signal))
    filtered_signal *= 1.0

    print(sr)

    # Remove the original audio file
    os.remove(audio)

    return filtered_signal, output_path


compress_ffmpeg('583_full_everyday-adventures_0158_preview.mp3')