from pydub import AudioSegment
import os

def m4a_convert(audio):

    # Get file extension
    file_name = os.path.basename(audio)
    file = os.path.splitext(file_name)
    
    file_audio = AudioSegment.from_file(audio, format="m4a")
    mp3_file_path = f"{file[0]}.mp3"
    file_audio.export(mp3_file_path, format="mp3")
    
    return mp3_file_path

# m4a_convert("Recording_4.m4a")