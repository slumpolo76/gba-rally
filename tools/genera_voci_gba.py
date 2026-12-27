"""Il tuo script per le voci con edge-tts (serve internet: pip install edge-tts, piu' ffmpeg).
Scrive i .wav in assets_in/voci al posto di quelli attuali; poi ricompila con: sh build.sh"""
import asyncio, subprocess
from pathlib import Path
import edge_tts

OUT_DIR = Path("assets_in/voci")
OUT_DIR.mkdir(parents=True, exist_ok=True)
VOICE = "en-US-GuyNeural"
CLIPS = {
    "ann_3": "Three!", "ann_2": "Two!", "ann_1": "One!", "ann_go": "Go!",
    "ann_checkpoint": "Checkpoint! Time extension!", "ann_final_lap": "Final lap!",
    "ann_finish": "Finish!", "ann_gameover": "Game over, yeah!",
    "nav_long_easy_right": "Long easy right!", "nav_easy_left": "Easy left!",
    "nav_medium_right": "Medium right!", "nav_caution_water": "Caution! Water!",
    "nav_hairpin_right": "Hairpin right! Maybe!",
    "nav_easy_right": "Easy right!", "nav_medium_left": "Medium left!", "nav_over_jump": "Over jump! Maybe!",
    "nav_long_medium_right": "Long medium right!", "nav_caution_hard_left": "Caution! Hard left!",
    "nav_easy_right_finish": "Easy right! Finish!",
    "nav_caution_tunnel": "Caution! Tunnel!", "nav_medium_right_tightens": "Medium right! Tightens!",
    "nav_over_bridge": "Over bridge! Straight!", "nav_hairpin_left": "Hairpin left! Maybe!",
    "nav_hard_hairpin_right": "Hard hairpin right!", "nav_tunnel_easy_left": "Tunnel! Easy left!",
    "nav_hard_right": "Hard right!", "nav_flat_out": "Flat out!",
    "nav_easy_right_flat_out": "Easy right! Flat out!", "nav_water_medium_left": "Caution! Water! Medium left!", "nav_hard_right_maybe": "Hard right! Maybe!",
}

async def build_samples():
    for name, text in CLIPS.items():
        tmp = OUT_DIR / f"{name}.mp3"
        out = OUT_DIR / f"{name}.wav"
        await edge_tts.Communicate(text, VOICE, rate="+15%", pitch="+5Hz").save(str(tmp))
        subprocess.run(["ffmpeg", "-y", "-i", str(tmp), "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le",
                        "-af", "highpass=f=300,lowpass=f=6000,volume=1.4", str(out)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tmp.unlink()
        print("Creato:", out)

asyncio.run(build_samples())
