# Tras `video.mjs render`: cambia el sonido de media/video.mp4 (el render lo nivela y lo limita, y eso
# aplasta la toma alta) por video/voice.wav con las dos voces bajadas por igual, y mide cada tramo.
import os, pathlib, re, subprocess
piece = pathlib.Path(__file__).parent.parent
mp4, tmp = piece / 'media' / 'video.mp4', piece / 'video' / 'work' / 'final.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4), '-i', str(piece / 'video' / 'voice.wav'),
                '-map', '0:v:0', '-map', '1:a:0', '-af', 'volume=-1.5dB:precision=double', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '384k', '-t', '20', '-movflags', '+faststart', str(tmp)], check=True)
os.replace(tmp, mp4)
def measure(*cut):
    log = subprocess.run(['ffmpeg', *cut, '-i', str(mp4), '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True, check=True).stderr.split('Summary:')[1]
    return float(re.search(r'I:\s+(\S+) LUFS', log)[1]), float(re.search(r'Peak:\s+(\S+) dBFS', log)[1])
for name, cut in [('todo', []), ('alta', ['-ss', '0.3', '-t', '3.2']), ('baja', ['-ss', '5.8', '-t', '3.2']),
                  ('baja 2', ['-ss', '12.6', '-t', '3.2'])]:
    print(name, '%.1f LUFS, %.1f dBTP' % measure(*cut))
