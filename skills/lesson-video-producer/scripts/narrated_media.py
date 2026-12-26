"""Local media primitives adapted from omics-slide-video (render_video, verify_video)."""

import json
import math
import re
import subprocess
import textwrap
import wave

from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageStat

FPS = 25
SAMPLE_RATE = 48000
SAMPLES_PER_FRAME = SAMPLE_RATE // FPS
SIZE = (1920, 1080)


def ffmpeg(*args, capture=False):
    return subprocess.run(
        ['ffmpeg', '-v', 'error', '-nostdin', *map(str, args)], check=True,
        stdout=subprocess.PIPE if capture else subprocess.DEVNULL, timeout=1800,
    ).stdout


def probe(path):
    return json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)], timeout=60))


def frame_count(seconds):
    return math.floor(seconds * FPS + .5)


def timestamp(frame):
    seconds, ms = divmod(frame * 1000 // FPS, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def captions(entries):
    return ''.join(
        f'{i}\n{timestamp(cue["start_frame"])} --> {timestamp(cue["end_frame"])}\n{wrap(cue["text"])}\n\n'
        for i, cue in enumerate(entries, 1))


def wrap(text):
    return textwrap.fill(text, width=48, break_long_words=False, break_on_hyphens=False)


def subtitle_entries(text):
    entries=[]
    for block in re.split(r'\n\s*\n',text.strip()):
        if block:
            number,timing,*lines=block.splitlines()
            entries.append((number,timing,' '.join(' '.join(lines).split())))
    return entries


def pcm(audio, temp):
    target = temp / 'speech.wav'
    ffmpeg('-y', '-i', audio, '-map', '0:a:0', '-ac', 1, '-ar', SAMPLE_RATE, '-c:a', 'pcm_s16le', target)
    with wave.open(str(target), 'rb') as wav:
        samples = wav.getnframes()
        return wav.readframes(samples), samples


def fitted(path):
    with Image.open(path) as source:
        return ImageOps.pad(source.convert('RGB'), SIZE, Image.Resampling.LANCZOS, color='white')


def fit_box(rect, source_size):
    x, y, width, height = rect
    scale = min(w / s for w, s in zip(SIZE, source_size, strict=True))
    w, h = (d * scale for d in source_size)
    dx, dy = (SIZE[0] - w) / 2, (SIZE[1] - h) / 2
    return tuple(round(n) for n in (dx + x*w, dy + y*h, dx + (x+width)*w, dy + (y+height)*h))


def paint(source, overlays, output):
    image = fitted(source)
    with Image.open(source) as original:
        source_size = original.size
    for overlay in overlays:
        x1, y1, x2, y2 = fit_box(overlay['rect'], source_size)
        if overlay['kind']=='reveal_mask':
            ImageDraw.Draw(image).rectangle((x1,y1,x2,y2),fill=tuple(overlay['color']))
        elif overlay['kind']=='annotation_tone':
            region=(x1,y1,x2,y2)
            patch=image.crop(region)
            background=Image.new('RGB',patch.size,tuple(overlay['background']))
            coverage=ImageOps.grayscale(ImageChops.difference(patch,background))
            _,maximum=coverage.getextrema()
            if maximum:
                coverage=coverage.point(lambda level: min(255,round(level*255/maximum)))
            image.paste(overlay['color'],region,coverage)
        elif overlay['kind'] == 'annotation':
            with Image.open(overlay['image']) as input_image:
                mark = input_image.convert('RGBA').resize((x2-x1, y2-y1), Image.Resampling.LANCZOS)
                image.paste(mark, (x1, y1), mark)
        elif overlay['kind'] == 'highlight':
            draw = ImageDraw.Draw(image)
            outline=draw.ellipse if overlay.get('shape')=='ellipse' else draw.rectangle
            if not overlay.get('localized'):
                outline((x1,y1,x2,y2), outline='white', width=8)
            outline((x1,y1,x2,y2), outline=overlay.get('color','#B44F15'), width=4)
        else:
            draw = ImageDraw.Draw(image)
            x, y = (x1+x2)//2, (y1+y2)//2
            target = (x1,y1,x2,y2) if overlay.get('localized') else (x-12,y-12,x+12,y+12)
            draw.ellipse(target, fill=overlay.get('color','#B44F15'), outline='white', width=3)
    image.save(output)
    return image


def pointer_frames(source, overlays, frames, scratch, stem):
    paths=[]
    for i in range(frames):
        t=i/max(1,frames-1)
        eased=t*t*(3-2*t)
        interactive=[{**r,'rect':[a+(b-a)*eased for a,b in zip(r['move_from'],r['rect'],strict=True)]}
                     if 'move_from' in r else r for r in overlays]
        frame=scratch/f'{stem}-move-{i:03d}.png'
        paint(source,interactive,frame)
        paths.append(frame)
    return paths


def encode_pointer(scratch, stem, target):
    ffmpeg('-framerate',FPS,'-i',scratch/f'{stem}-move-%03d.png','-an','-c:v','libx264',
           '-preset','veryfast','-crf',18,'-bf',0,'-pix_fmt','yuv420p',target)


def encode_visual(source, frames, target, *, motion=False):
    # Clip inputs are prechecked to fit their cue. Freeze the actual endpoint for any remaining hold.
    scale = 'scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,setsar=1'
    settings = ['-r', FPS, '-vf', scale + (',tpad=stop=-1:stop_mode=clone' if motion else '')]
    ffmpeg(*([] if motion else ['-loop', '1', '-framerate', FPS]), '-i', source,
           '-map','0:v:0','-an', *settings, '-frames:v', frames, '-c:v', 'libx264',
           '-preset', 'veryfast', '-crf', 18, '-bf', 0, '-pix_fmt', 'yuv420p', target)


def decode_frame(video, frame):
    data = ffmpeg('-ss', f'{frame/FPS:.6f}', '-i', video, '-frames:v', '1',
                  '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-', capture=True)
    return Image.frombytes('RGB', SIZE, data)


def visual_difference(observed, expected):
    difference = ImageChops.difference(observed, expected)
    return sum(ImageStat.Stat(difference).mean) / 3


def silence(wav, frames):
    wav.writeframesraw(bytes(frames * SAMPLES_PER_FRAME * 2))


def encode_outputs(scratch, stage, language, video):
    audio = scratch / 'narration.wav'
    ffmpeg('-i', audio, '-c:a', 'aac', '-b:a', '128k', '-metadata:s:a:0',
           f'language={language}', stage / 'Narration.m4a')
    if video:
        ffmpeg('-f', 'concat', '-safe', 1, '-i', scratch / 'clips.txt', '-i', stage / 'Narration.m4a',
               '-i', stage / 'Captions.srt', '-map', '0:v:0', '-map', '1:a:0', '-map', '2:s:0',
               '-c:v', 'copy', '-c:a', 'copy', '-c:s', 'mov_text', '-metadata:s:a:0', f'language={language}',
               '-metadata:s:s:0', f'language={language}', '-movflags', '+faststart', stage / 'Narrated-Presentation.mp4')


def verify_streams(directory, report):
    expected = report['total_frames'] / FPS
    video = report['mode'] == 'video'
    targets = [('Narration.m4a', {'audio'})]
    if video:
        targets.append(('Narrated-Presentation.mp4', {'video','audio','subtitle'}))
    for name, types in targets:
        path = directory / name
        meta = probe(path)
        streams = {stream['codec_type']:stream for stream in meta['streams']}
        if len(meta['streams']) != len(types) or streams.keys() != types:
            raise ValueError(f'{name} has unexpected streams.')
        if not math.isclose(float(meta['format']['duration']), expected, abs_tol=1/FPS):
            raise ValueError(f'{name} duration disagrees with the measured timeline.')
        audio = streams['audio']
        if int(audio['sample_rate']) != SAMPLE_RATE or not math.isclose(float(audio['duration']), expected, abs_tol=1/FPS):
            raise ValueError(f'{name} audio and delivery timeline disagree.')
        maps = ['-map', '0:a:0']
        if video and name.endswith('.mp4'):
            visuals = streams['video']
            if ((visuals['width'],visuals['height']) != SIZE or visuals['avg_frame_rate'] != f'{FPS}/1'
                    or int(visuals['nb_frames']) != report['total_frames']):
                raise ValueError('Rendered video frame count, dimensions or frame rate differs from the timeline.')
            maps.extend(['-map','0:v:0'])
            observed = ffmpeg('-i', path, '-map', '0:s:0', '-f', 'srt', '-', capture=True).decode()
            if subtitle_entries(observed) != subtitle_entries(captions(report['captions'])):
                raise ValueError('Embedded subtitles disagree with the narration cues.')
        ffmpeg('-xerror', '-i', path, *maps, '-f', 'null', '-')
    if (directory/'Captions.srt').read_text(encoding='utf-8') != captions(report['captions']):
        raise ValueError('Caption sidecar differs from the measured narration cues.')
