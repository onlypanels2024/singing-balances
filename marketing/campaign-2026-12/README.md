# ShowFee 4-week campaign (7 Dec 2026 – 3 Jan 2027)

Source for the campaign images and reels.

- `posts.html` – every feed image, carousel slide and Story background (rendered by `rposts.js` to 1080x1350 / 1080x1920 PNG).
- `reels.html` – the 7 silent reels (rendered frame by frame by `rreels.js` to 1080x1920 MP4).
- App screens and screen recordings come from `.github/uitest/quick.sh` on this branch (run the full-test workflow with QUICK present);
  `squeeze.py` shortens long still moments in the recordings; `web.js` captures the website's demo booking page and dashboard.
- `img/` and `frames/` are not stored here (large); recreate them by re-running the capture.

## Welcome advert (paid ad)
- `welcome.html` 30s version, `welcome-long.html` 60s silent version (current): `PAGE=welcome-long.html node rwelcome.js video welcome`
- `python3 music.py 30 welcome-music.wav` makes the original music (synthesised, owned by ShowFee)
- then mux: `ffmpeg -i reels/welcome.mp4 -i welcome-music.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest welcome-ad.mp4`
