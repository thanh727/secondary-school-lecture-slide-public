from pathlib import Path
import hashlib
import json
import math
import shutil
import struct
import sys
import tempfile
import unittest
import wave
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/lesson-video-producer/scripts"))
try:
    import lesson_video as video
    from PIL import Image
except ImportError:
    video=None

@unittest.skipUnless(video is not None,"Pillow unavailable")
class TestVideo(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        # Synthetic media fixture, not real lesson or spoken audio.
        (self.root/"lesson.pptx").write_bytes(b"fixture source")
        Image.new("RGB",(640,360),"#d8eddf").save(self.root/"slide.png")
        with wave.open(str(self.root/"sound.wav"),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000)
            w.writeframes(b"".join(struct.pack("<h",round(800*math.sin(i/48000*440*math.tau))) for i in range(24000)))
        self.seg={"slide":1,"text":"Quan sát hình ảnh.","overlays":[{"kind":"highlight","rect":[0.1,0.1,0.4,0.4]}]}
        self.script={"status":"APPROVED","approval_evidence":"synthetic fixture","deck_sha256":self.rec("lesson.pptx")["sha256"],"segments":[self.seg]}
        (self.root/"script.json").write_text(json.dumps(self.script),encoding="utf-8")
        self.manifest={"deck":self.rec("lesson.pptx"),"approved_script":self.rec("script.json"),"language":"vie","segments":[{**self.seg,"image":self.rec("slide.png"),"audio":self.rec("sound.wav")}]}
        self.spec=self.root/"spec.json";self.save()
    def tearDown(self):self.temp.cleanup()
    def rec(self,name):return {"path":name,"sha256":video.digest(self.root/name)}
    def save(self):self.spec.write_text(json.dumps(self.manifest),encoding="utf-8")
    def test_approval_and_hash(self):
        self.assertEqual(len(video.load_spec(self.spec)[1]),1)
        self.manifest["segments"][0]["text"]="Wrong";self.save()
        with self.assertRaises(ValueError):video.load_spec(self.spec)
        self.manifest["segments"][0]["text"]=self.seg["text"];self.save()
        (self.root/"slide.png").write_bytes(b"tamper")
        with self.assertRaises(ValueError):video.load_spec(self.spec)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg unavailable")
    def test_render_and_verify(self):
        output=self.root/"delivery"
        report=video.produce(self.spec,output)
        self.assertEqual(report["total_frames"],13)
        self.assertEqual(video.verify(output)["status"],"TECHNICAL_PASS")
        self.assertIn("HOLD",report["review"])
        (output/"Captions.srt").write_text("tampered")
        with self.assertRaises(ValueError):video.verify(output)
if __name__=="__main__":unittest.main()
