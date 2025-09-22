import numpy as np
import os
import soundfile as sf
import math

def rms_compression(signal, window_size, threshold_dBFS=-30, ratio=20, attack_ms=0.4, release_ms=100):
    # Initialize state variables
    rms_estimate = 0.0
    gain = 1.0
    alpha_a = np.exp(-1.0 / (attack_ms * 0.001 * 48000.0))
    alpha_r = np.exp(-1.0 / (release_ms * 0.001 * 48000.0))

    # Convert threshold from dBFS to linear scale
    max_val = np.max(np.abs(signal))
    threshold = max_val * 10**(threshold_dBFS / 20.0)

    # Split the signal into overlapping windows
    windows = np.array_split(signal, len(signal) // window_size)
    compressed_signal = np.array([])

    for window in windows:
        # Compute the RMS value of the window
        rms = np.sqrt(np.mean(window**2))

        # Apply gain function based on the RMS value and fixed threshold
        gain_reduction = np.minimum(1, (rms / threshold) ** (1 / ratio))
        gain = np.maximum(gain_reduction, gain * alpha_r)

        # Update the RMS estimate using an exponential moving average
        rms_estimate = alpha_a * rms + (1 - alpha_a) * rms_estimate

        # Apply the gain to the window
        compressed_window = gain * window

        # Concatenate the compressed windows to form the compressed signal
        compressed_signal = np.concatenate((compressed_signal, compressed_window))

    return compressed_signal


def compress(audio):
    # Load the audio file
    signal, sr = sf.read(audio)
    print(sr)

    # Apply the compression
    compressed_signal = rms_compression(signal, window_size=512)

    # Normalize the compressed signal to 0dBFS
    compressed_signal /= np.max(np.abs(compressed_signal))
    compressed_signal *= 1.0

    print("zzzzzzzzzzzzzzzzzzzzzzzz")
    print(sr)

    # Save the compressed audio to a file
    output_filename = os.path.splitext(os.path.basename(audio))[0] + "-p.wav"
    output_path = os.path.join(os.path.dirname(audio), output_filename)
    output = sf.write(output_path, compressed_signal, sr)
    return output, output_path


def generate_compand_points(threshold, ratio, attack_time):
    """Generates the points parameter for the compand filter."""
    points = f"{threshold}/{threshold}"
    for i in range(1, 6):
        input_level = threshold + i * (0 - threshold) / 5
        if input_level < 0:
            output_level = threshold + i * (0 - threshold) / (ratio * 5)
        else:
            output_level = threshold + input_level * (1 / ratio - 1)
        points += f"|{int(input_level)}/{int(output_level)}"
    points += f"|0/-{int(threshold*0.8)}"
    points += f"|{attack_time}/{int(threshold*0.8-15)}"
    points += f"|{attack_time+1}/{int(threshold*0.3)}"
    return points

import math
'points=-60/-60|-40/-15|-30/-9|-20/-7|0/-5|20/-5'

def compand_points(threshold, ratio):
    # Calculate the points for the compand filter
    value1 = threshold
    value2 = int(threshold * 0.75)
    value3 = int(threshold * 0.50)
    points = f'points=-60/-60|{threshold}/{(threshold/ratio):.1f}|{value2}/{(value2/ratio):.1f}|{value3}/{(value3/ratio):.1f}|0/-5|20/-5'
    return points

# Example usage
threshold = -50
ratio = 100
command = compand_points(threshold, ratio)
print(command)








# compress('Prova_Genta_48.wav')

# print(generate_compand_points(-60, 1.7, 6))
