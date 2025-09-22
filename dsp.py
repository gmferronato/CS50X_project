import numpy as np
import os
# import soundfile as sf
from scipy.signal import butter, lfilter
from pydub import AudioSegment
import pydub
import subprocess
import io
import librosa
import librosa.display
import matplotlib.pyplot as plt
import mpld3




#Simple compressor

# Compression algorithm
# def rms_compression(signal, window_size, compression_ratio=10):
#     # Split the signal into overlapping windows
#     windows = np.array_split(signal, len(signal) // window_size)
#     compressed_signal = np.array([])
#     for window in windows:
#         # Compute the RMS value of the window
#         rms = np.sqrt(np.mean(window**2))
#         # Apply gain function based on the RMS value
#         gain = 1.0 / (1.0 + compression_ratio * (rms / np.max(np.abs(signal))))
#         # Apply the gain to the window
#         compressed_window = gain * window
#         # Concatenate the compressed windows to form the compressed signal
#         compressed_signal = np.concatenate((compressed_signal, compressed_window))
#     return compressed_signal

# More elaborate compressor


# Compressor with signal softner (WORKING with mono files)

def compand_points(threshold, ratio):
    # Calculate the points for the compand filter
    value1 = threshold
    value2 = int(threshold * 0.75)
    value3 = int(threshold * 0.50)
    points = f'points=-60/-60|{threshold}/{(threshold/ratio):.1f}|{value2}/{(value2/ratio):.1f}|{value3}/{(value3/ratio):.1f}|0/-5|20/-5'
    return points

# def rms_compression(signal, window_size, compression_ratio=30, threshold_db=-1, attack_time_ms=16, release_time_ms=160, smoothing_factor=0.99, knee_width_db=5):
#     print('rms_compression has started')
#     # Convert threshold from dB to linear scale
#     threshold = 10 ** (threshold_db / 20)

#     # Convert attack and release times from ms to seconds
#     attack_time = attack_time_ms / 1000
#     release_time = release_time_ms / 1000

#     # Convert knee width from dB to linear scale
#     knee_width = 10 ** (knee_width_db / 20)

#     # Initialize gain to 1.0
#     gain = 1.0

#     # Initialize envelope to zero
#     envelope = 0.0

#     # Split the signal into overlapping windows
#     windows = np.array_split(signal, len(signal) // window_size)
#     compressed_signal = np.array([])
#     for window in windows:
#         # Compute the RMS value of the window
#         rms = np.sqrt(np.mean(window ** 2))

#         # Update the envelope using attack and release times
#         envelope += attack_time * (rms - envelope) * (rms > envelope)
#         envelope -= release_time * (envelope - rms) * (rms < envelope)

#         # Compute the dynamic threshold
#         dynamic_threshold = threshold + (envelope - threshold) * (envelope > threshold)

#         # Compute the gain based on the RMS value and dynamic threshold
#         if rms < (dynamic_threshold - knee_width / 2):
#             gain = 1.0
#         elif rms > (dynamic_threshold + knee_width / 2):
#             gain = 1.0 / (1.0 + compression_ratio * ((rms / dynamic_threshold) - 1))
#         else:
#             knee_slope = compression_ratio / knee_width
#             gain = 1.0 / (1.0 + knee_slope * (rms - dynamic_threshold + knee_width / 2))

#         # Apply the gain to the window
#         compressed_window = gain * window

#         # Smooth the compressed window using a first-order IIR filter
#         if len(compressed_signal) > 0:
#             compressed_window = smoothing_factor * compressed_window + (1 - smoothing_factor) * compressed_signal[-1]

#         # Concatenate the compressed windows to form the compressed signal
#         compressed_signal = np.concatenate((compressed_signal, compressed_window))

#     return compressed_signal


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

# def waveform(audio, samplerate):
#     sig, rate = librosa.load(audio, sr=samplerate)
#     plt.figure(figsize=(15, 5))
#     librosa.display.waveshow(sig, sr=samplerate)  

#     # convert the plot to HTML code using mpld3
#     wave_plot = mpld3.fig_to_html(plt.gcf())
#     return wave_plot

def compress(audio, ratio=3, attack=0.4, threshold=-40, cut_freq=70, bitrate=256, target_samplerate=32000, channels=1):
    # Get file extension
    file_name = os.path.basename(audio)
    file = os.path.splitext(file_name)
    extension = file[1]

    # Check if it is a wav file
    print("+++++ COMPRESS - DSP PRINTINGS: +++++")
    print(extension, file[0])

    output_path = f"{file[0]}-p.mp3"

    # Load the audio file
    # signal, sr = sf.read(audio)
    # print(sr)

    # Check if the sampling rate is not equal to 48000 hz
    # if sr != target_samplerate:
    #     # Resample audio to target sample rate
    #     signal = librosa.resample(signal, orig_sr=sr, target_sr=target_samplerate)
    #     sr = target_samplerate
    #     print(f"Resampled audio to {sr} Hz")

    # Check if the signal is stereo and convert to mono if necessary
    # if signal.ndim > 1 and signal.shape[1] > 1:
    #     # Signal is stereo, convert to mono
    #     mono_signal = np.mean(signal, axis=1)
    #     signal = mono_signal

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
        output_path]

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
        output_path]

    
    # f"compand=attacks={attack/1000}:points=-60/-900|-45/-15|-27/-9|0/-7|20/-7:gain=5",
    

    # command = ['ffmpeg', '-i', audio, '-af', f'compand=attacks={attack}:decays={release}:points=-{treshold}/{ratio}|-90/-90|-70/-70|-30/-10|0/{0}:soft-knee=6dB', '-y', '-vn', '-ar', f'{target_samplerate}', '-ac', '1', '-acodec', 'libmp3lame', '-b:a', f'{bitrate}k', f'{file[0]}-p.mp3']
    subprocess.run(command, check=True)

    # Load the compressed audio file

    
    # compressed_signal, sr = sf.read(output_path)

    # # Apply the filtering
    # filtered_signal = four_pole_lowcut_filter(compressed_signal, sr, cutoff_freq=cut_freq)

    # print('After compression')

    # # Normalize the filtered signal to 0dBFS
    # filtered_signal /= np.max(np.abs(filtered_signal))
    # filtered_signal *= 1.0

    # print(sr)

    # Remove the original audio file
    os.remove(audio)

    return output_path

# def compress(audio, ratio, attack, release, treshold, cut_freq, bitrate, target_samplerate):

#     # Get file extension
#     file_name = os.path.basename(audio)
#     file = os.path.splitext(file_name)
#     extension = file[1]

#     # Check if it is a wav file
#     print("+++++ COMPRESS - DSP PRINTINGS: +++++")
#     print(extension, file[0])

#     # Load the audio file
#     signal, sr = sf.read(audio)
#     print(sr)

#     # Check if the sampling rate is not equal to 48000 hz
#     if sr != target_samplerate:
#         # Resample audio to target sample rate
#         signal = librosa.resample(signal, orig_sr=sr, target_sr=target_samplerate)
#         sr = target_samplerate
#         print(f"Resampled audio to {sr} Hz")

#     # Check if the signal is stereo and convert to mono if necessary
#     if signal.ndim > 1 and signal.shape[1] > 1:
#         # Signal is stereo, convert to mono
#         mono_signal = np.mean(signal, axis=1)
#         signal = mono_signal

#     print('Before compression')
#     # Apply the compression
#     compressed_signal = rms_compression(signal, window_size=1024, compression_ratio=ratio, threshold_db=treshold, attack_time_ms=attack, release_time_ms=release)


#     # Apply the filtering
#     filtered_signal = four_pole_lowcut_filter(compressed_signal, sr, cutoff_freq=cut_freq)


#     print('After compression')
#     # Normalize the compressed signal to 0dBFS
#     # compressed_signal /= np.max(np.abs(compressed_signal))
#     # compressed_signal *= 1.0

#     # Normalize the filtered signal to 0dBFS
#     filtered_signal /= np.max(np.abs(filtered_signal))
#     filtered_signal *= 1.0

#     print(sr)

#     # Save the compressed audio to a file
#     output_filename = os.path.splitext(os.path.basename(audio))[0] + f"-p{extension}"
#     output_path = os.path.join(os.path.dirname(audio), output_filename)


#     # Write the compressed audio to a temporary WAV file
#     temp_wav_file = f"{os.path.splitext(output_path)[0]}.wav"
#     sf.write(temp_wav_file, filtered_signal, sr)

#     # Convert the WAV file to a CBR MP3 file
#     output = pydub.AudioSegment.from_wav(temp_wav_file).set_frame_rate(target_samplerate).set_channels(1).export(output_path, format="mp3", bitrate=f"{bitrate}k")

#     # Remove the original audio file and the temporary WAV file
#     os.remove(audio)
#     os.remove(temp_wav_file)

#     return output, output_path




    # # Write the compressed audio to the output file in the specified format
    # output = sf.write(output_path, filtered_signal, sr)

    # # Clean up the temporary WAV file
    # os.remove(audio)

    # # output = sf.write(output_path, filtered_signal, sr)
    # return output, output_path


# audio = "Prova_Genta 48.wav"
# compress('Genta 48.mp3')




































# def rms_compression(signal, window_size, compression_ratio=50, threshold_dbfs=-50, attack_time_ms=1000, release_time_ms=50):
#     # Convert threshold from dBFS to linear scale
#     threshold = 10**(threshold_dbfs/20)

#     # Convert attack and release times from ms to seconds
#     attack_time = attack_time_ms / 1000
#     release_time = release_time_ms / 1000

#     # Initialize gain to 1.0
#     gain = 1.0

#     # Initialize envelope to zero
#     envelope = 0.0

#     # Split the signal into overlapping windows
#     windows = np.array_split(signal, len(signal) // window_size)
#     compressed_signal = np.array([])
#     for window in windows:
#         # Compute the RMS value of the window
#         rms = np.sqrt(np.mean(window**2))

#         # Update the envelope using attack and release times
#         envelope += attack_time * (rms - envelope) * (rms > envelope)
#         envelope -= release_time * (envelope - rms) * (rms < envelope)

#         # Compute the gain based on the RMS value and envelope
#         if envelope >= threshold:
#             gain = threshold / (threshold + compression_ratio * (envelope - threshold))
#         else:
#             gain = 1.0

#         # Apply the gain to the window
#         compressed_window = gain * window

#         # Concatenate the compressed windows to form the compressed signal
#         compressed_signal = np.concatenate((compressed_signal, compressed_window))
#     return compressed_signal