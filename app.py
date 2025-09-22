import os
from flask import Flask, render_template, request, send_file, after_this_request, redirect, url_for
from werkzeug.utils import secure_filename
from dsp import compress
from converter import mp3_converter
from time import sleep
from threading import Thread
import datetime
import atexit
import mimetypes
import subprocess
import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')


flask_app = Flask(__name__)


@flask_app.route("/", methods = ['GET', 'POST'])
def index():
    if request.method == 'POST':
        f = request.files['file']
        global file            
        f.save(secure_filename(f.filename))
        file = secure_filename(f.filename)
         
           
        return render_template("success.html", file=file)


    return render_template("index.html")

@flask_app.route("/success")
def success():
    
    # Retrieve data from original file
    audio_file = file
    y, sr = librosa.load(audio_file)
    sr = librosa.get_samplerate(file)
    name = (file.split('.'))
    title = name[0]
    extension = name[1]
    time = round(librosa.get_duration(filename=audio_file))
    duration = str(datetime.timedelta(seconds=time))
    print(f'The file is {duration} seconds long')

    # Plot waveform    
    plt.rcParams['axes.facecolor'] = 'whitesmoke' # set background color to white
    plt.figure(figsize=(14, 5))
    librosa.display.waveshow(y, sr=sr, color='#4CAF50', axis='off')
    # plt.title(title)
    # plt.xlabel("Time (seconds)")
    # plt.ylabel("Amplitude")
    # plt.tight_layout()
    plt.savefig("static/images/waveform.png", facecolor='whitesmoke')
    plt.close()

    
    return render_template("success.html", title=title, sr=sr, extension=extension, duration=duration)

@flask_app.route("/failure")
def failure():
    return render_template("failure.html")    

@flask_app.route("/download")
def download():
    # get the file path parameter from the URL
    file_path = request.args.get('file_path')

    print(file_path.upper())

    response = send_file(file_path, as_attachment=True)

    # use Flask's send_file function to send the file to the user for download
    @after_this_request
    def delete_file(response):
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
            else:
                print(f"Error: {file_path} not found")
        except Exception as e:
            print(f"Error deleting {file_path}: {e}")
        return response

    return response



# Process the file
@flask_app.route("/process", methods = ['GET', 'POST'])
def process():
    global file
    if request.method == 'POST':
        try:
            compression_ratio = int(request.form['compression_ratio'])
            treshold = int(request.form['treshold'])
            attack_time = float(request.form['attack_time'])
            # release_time = int(request.form['release_time'])
            target_samplerate = int(request.form['sampling_rate'])
            cutoff_freq = int(request.form['low_cut'])
            bitrate = int(request.form['bitrate'])
            format = int(request.form['format'])
            convert = 'convert' in request.form


            print('+++++ PROCESS - APP PRINTINGS: +++++')
            extension = os.path.splitext(os.path.basename(file))
            print(extension[1])
            print(file)
            print(convert)
            print(bitrate)

            # if extension[1] != ".mp3":
            #     # Convert file to mp3
            #     file = mp3_converter(file)
            #     print("file converted to mp3")
            #     extension = os.path.splitext(os.path.basename(file))

            if convert == True:
                file_path = mp3_converter(file, target_samplerate, bitrate)
                print('ONLY MP3')

            else:    
                file_path = compress(file, compression_ratio, attack_time, treshold, cutoff_freq, bitrate, target_samplerate, format)
                print('PROCESSED MP3')

            print('ZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZZ')
            print(file_path)
            
            return redirect(url_for('download', file_path=file_path))


        except Exception as e:
            print(str(e))
            return 'Unable to process file!'


if __name__ == '__main__':
    flask_app.run(debug=True)
