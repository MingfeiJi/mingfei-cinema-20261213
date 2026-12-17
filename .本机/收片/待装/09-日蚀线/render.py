"""Render a film or a shot from its own portable source directory."""
from pathlib import Path
import argparse, json, os, subprocess, sys

def command():
    p = argparse.ArgumentParser(description='《日蚀线》纯代码渲染')
    p.add_argument('--width', type=int, default=1920, help='输出宽度，32 的整数倍')
    p.add_argument('--samples', type=int, default=12, help='每帧基础采样数，8 以上自动给高速段加采样')
    p.add_argument('--camera', type=float, default=1., help='起步速度 0.2–1.8，切点固定')
    p.add_argument('--light', type=float, default=0., help='太阳仰角偏移，单位度，范围 ±20')
    p.add_argument('--start', type=float, default=0., help='起点秒数')
    p.add_argument('--end', type=float, default=56., help='终点秒数，不含终点帧')
    p.add_argument('--out', help='输出路径。默认整片写 preview.mp4，测试段写 study.mp4')
    p.add_argument('--poster', type=float, default=35., help='整片海报时间，单位秒')
    p.add_argument('--hardware', action='store_true', help='启用 VideoToolbox 硬件编码')
    p.add_argument('--silent-pass', action='store_true', help='仅渲染画面')
    a = p.parse_args()
    if a.width < 320 or a.width % 32: p.error('宽度需为 32 的整数倍，至少 320')
    if not .2 <= a.camera <= 1.8 or not -20 <= a.light <= 20: p.error('相机速度或太阳角度超出范围')
    if not 0 <= a.start < a.end <= 56 or not 1 <= a.samples <= 32: p.error('时间范围 0–56 秒，采样数 1–32')
    beg, stop = round(24*a.start), round(24*a.end)
    if stop <= beg: p.error('这个区间不足一帧')
    full = (beg == 0 and stop == 1344 and not a.silent_pass)
    output = Path(a.out or ('preview.mp4' if full else 'study.mp4'))
    if output.suffix.lower() != '.mp4': p.error('输出文件请使用 .mp4 扩展名')
    if output == Path('preview.mp4') and not 0 <= a.poster <= (stop-beg-1)/24:
        p.error('封面帧位于输出时段外。测试片可用 --out study.mp4 另存')
    return a, beg, stop, output

def render():
    a, beg, stop, output = command()
    w = a.width
    h = 2*round(.425*w/2)
    height = 9*w//16
    subprocess.run(['make'], check=True)
    env = {**os.environ, 'OPENBLAS_NUM_THREADS':'1', 'OMP_NUM_THREADS':'1'}
    cache = Path('.build')
    score = cache/'score.wav'
    if not a.silent_pass and (not score.exists() or score.stat().st_mtime < Path('score.py').stat().st_mtime):
        subprocess.run([sys.executable,'score.py'], env=env, check=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    stage = cache/(output.stem+'.stage')
    lens = ['.build/lens', str(w), str(h), str(a.samples), str(a.camera), str(a.light), str(beg), str(stop)]
    ff = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-video_size',f'{w}x{h}',
          '-framerate','24','-i','pipe:0']
    if not a.silent_pass:
        ff += ['-ss',str(beg/24),'-i',str(score),'-c:a','aac','-b:a','256k']
    vf = f'scale=out_color_matrix=bt709:out_range=tv,pad={w}:{height}:0:(oh-ih)/2:black,format=yuv420p,setsar=1'
    vf += ',setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    ff += ['-t',str((stop-beg)/24),'-filter_threads','2','-vf',vf,
           '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    if a.hardware:
        ff += ['-c:v','h264_videotoolbox','-profile:v','high','-b:v',f'{round(w*w*.005)}k']
    else:
        ff += ['-c:v','libx264','-preset','fast','-threads','4','-crf','15','-profile:v','high',
               '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709']
    with subprocess.Popen(lens,stdout=subprocess.PIPE) as raw:
        try:
            subprocess.run(ff+['-movflags','+faststart','-f','mp4',str(stage)],stdin=raw.stdout,check=True)
        finally:
            raw.stdout.close()
        if raw.wait() != 0: sys.exit('Metal 渲染中断')
    # Check the stage before replacing a previously playable master.
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',stage]))['streams']
    if int(streams[0].get('nb_frames',0)) != stop-beg: sys.exit('输出帧数不符')
    if any(streams[0].get(tag)!='bt709' for tag in ('color_space','color_primaries','color_transfer')):
        sys.exit('BT.709 色彩标记不完整')
    if not a.silent_pass and (len(streams)<2 or streams[1]['codec_name']!='aac'):
        sys.exit('未找到 AAC 音轨')
    poster = output == Path('preview.mp4') and not a.silent_pass
    if poster:
        tmp = cache/'poster.stage'
        tmp.unlink(missing_ok=True)
        subprocess.run(['ffmpeg','-loglevel','error','-threads','2','-ss',str(a.poster),'-i',stage,
                        '-frames:v','1','-threads','1','-q:v','1','-f','image2','-vcodec','mjpeg','-y',tmp],check=True)
        if not tmp.is_file() or tmp.stat().st_size == 0: sys.exit('封面帧提取失败')
    os.replace(stage,output)
    if poster: os.replace(tmp,'poster.jpg')

if __name__=='__main__':
    render()
