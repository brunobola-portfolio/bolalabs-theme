// Cuts short social clips and the GitHub social preview from the launch film and the poster:
//   media/social/bolalabs-square.mp4   (1080x1080, ~30 s: intro, before/after, meters, install)
//   media/social/social-preview.png    (1280x640, for GitHub → Settings → Social preview)
// Run after `node film.mjs` and `node gifs.mjs`.
import { execFileSync } from "node:child_process";
import { mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { SCENES } from "./timeline.mjs";

const MEDIA = join(dirname(fileURLToPath(import.meta.url)), "..");
const OUT = join(MEDIA, "social");
mkdirSync(OUT, { recursive: true });
const FILM = join(MEDIA, "bolalabs-film.mp4");
const BG = "0x0B1220";
const X = 0.6; // crossfade into the outro, seconds

const [a0, a1] = [SCENES.intro[0], SCENES.meters[1]];
const [b0, b1] = SCENES.outro;
const off = a1 - a0 - X;

function clip(name, w, h) {
  const fit = `scale=${w}:-2,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2:color=${BG},setsar=1`;
  const fc = [
    `[0:v]trim=${a0}:${a1},setpts=PTS-STARTPTS,${fit}[v1]`,
    `[0:v]trim=${b0}:${b1},setpts=PTS-STARTPTS,${fit}[v2]`,
    `[v1][v2]xfade=transition=fade:duration=${X}:offset=${off},format=yuv420p[v]`,
    `[0:a]atrim=${a0}:${a1},asetpts=PTS-STARTPTS[a1]`,
    `[0:a]atrim=${b0}:${b1},asetpts=PTS-STARTPTS[a2]`,
    `[a1][a2]acrossfade=d=${X}[a]`,
  ].join(";");
  const out = join(OUT, name);
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", FILM, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
    "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]);
  console.log(name, (statSync(out).size / 1e6).toFixed(2), "MB");
}

clip("bolalabs-square.mp4", 1080, 1080);

// GitHub social preview: 2:1, the poster scaled to fit on the navy background
const prev = join(OUT, "social-preview.png");
execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-i", join(MEDIA, "poster.png"), "-vf",
  `scale=1280:-2,crop=1280:640:0:(ih-640)/2`, prev]);
console.log("social-preview.png", (statSync(prev).size / 1e6).toFixed(2), "MB");
