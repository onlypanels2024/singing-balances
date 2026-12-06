# Keeps every change in a screen recording but shortens long still moments to at most CAP seconds.
import subprocess, re, sys, os, glob
src, ss, outdir, cap = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
tmp = outdir + '_k'; os.makedirs(tmp, exist_ok=True); os.makedirs(outdir, exist_ok=True)
for f in glob.glob(tmp + '/*') + glob.glob(outdir + '/*'): os.remove(f)
log = subprocess.run(['ffmpeg', '-v', 'info', '-y', '-ss', ss, '-i', src, '-vf', 'mpdecimate=hi=64*24:lo=64*10:frac=0.2,showinfo,scale=720:-2',
                      '-fps_mode', 'vfr', '-q:v', '3', tmp + '/%05d.jpg'], capture_output=True, text=True).stderr
pts = [float(m) for m in re.findall(r'pts_time:([\d.]+)', log)]
end = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout) - float(ss)
files = sorted(glob.glob(tmp + '/*.jpg'))
n = 0
for i, f in enumerate(files):
    gap = (pts[i + 1] if i + 1 < len(pts) else end) - pts[i]
    k = max(1, round(min(gap, cap) * 30))
    for _ in range(k):
        n += 1; os.link(f, f'{outdir}/{n:04d}.jpg')
print(os.path.basename(outdir), n, 'frames', round(n / 30, 1), 's')
