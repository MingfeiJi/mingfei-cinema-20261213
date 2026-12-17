from pathlib import Path
p=Path("\u91cd\u526a.py");s=p.read_text()
assert "wav=proof/(nm+'-\u65f6\u95f4\u7ebf.wav')" in s, "wav=proof/(nm+'-\u65f6\u95f4\u7ebf.wav')"
s=s.replace("wav=proof/(nm+'-\u65f6\u95f4\u7ebf.wav')","mix_file=proof/(nm+'-\u65f6\u95f4\u7ebf.wav')")
assert "wav.is_file()" in s, "wav.is_file()"
s=s.replace("wav.is_file()","mix_file.is_file()")
assert "wav.stat()" in s, "wav.stat()"
s=s.replace("wav.stat()","mix_file.stat()")
assert "wav.unlink()" in s, "wav.unlink()"
s=s.replace("wav.unlink()","mix_file.unlink()")
assert "filepath=str(wav)" in s, "filepath=str(wav)"
s=s.replace("filepath=str(wav)","filepath=str(mix_file)")
p.write_text(s)
