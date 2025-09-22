import os
from pydub import AudioSegment
import subprocess

def mp3_converter(audio, sr, bitrate):
    # Get file extension
    file_name = os.path.basename(audio)
    file = os.path.splitext(file_name)
    extension = file[1].split('.')
    audio_format = extension[1]
    if audio_format == 'aif':
        audio_format = 'aiff'
    
    # Convert the audiofile into an mp3
    mp3_file_path = f"{file[0]}-p.mp3"
    subprocess.run(['ffmpeg', '-i', audio, '-c:a', 'libmp3lame',"-ar", f"{sr}", '-b:a', f'{bitrate}k', mp3_file_path])


    # Remove the original file
    os.remove(audio)

    return mp3_file_path




# mp3_converter("Genta OGG.ogg")