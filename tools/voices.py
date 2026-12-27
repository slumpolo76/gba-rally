"""Chiamate vocali: sintetizza (offline, SVOX Pico) quelle che mancano in assets_in/voci.
Se in quella cartella ci sono gia' i .wav con questi nomi (per esempio fatti con genera_voci_gba.py), si usano quelli."""
import os, subprocess
CLIPS={"ann_3":"Three!","ann_2":"Two!","ann_1":"One!","ann_go":"Go!",
 "ann_checkpoint":"Checkpoint! Time extension!","ann_final_lap":"Final lap!","ann_finish":"Finish!",
 "ann_gameover":"Game over, yeah!","nav_long_easy_right":"Long easy right!","nav_easy_left":"Easy left!",
 "nav_medium_right":"Medium right!","nav_caution_water":"Caution! Water!","nav_hairpin_right":"Hairpin right! Maybe!",
 "nav_easy_right":"Easy right!","nav_medium_left":"Medium left!","nav_over_jump":"Over jump! Maybe!",
 "nav_long_medium_right":"Long medium right!","nav_caution_hard_left":"Caution! Hard left!",
 "nav_easy_right_finish":"Easy right! Finish!",
 "nav_caution_tunnel":"Caution! Tunnel!","nav_medium_right_tightens":"Medium right! Tightens!",
 "nav_over_bridge":"Over bridge! Straight!","nav_hairpin_left":"Hairpin left! Maybe!",
 "nav_hard_hairpin_right":"Hard hairpin right!","nav_tunnel_easy_left":"Tunnel! Easy left!",
 "nav_hard_right":"Hard right!","nav_flat_out":"Flat out!",
 "nav_easy_right_flat_out":"Easy right! Flat out!","nav_water_medium_left":"Caution! Water! Medium left!","nav_hard_right_maybe":"Hard right! Maybe!"}
os.makedirs('assets_in/voci',exist_ok=True)
for n,t in CLIPS.items():
    out='assets_in/voci/%s.wav'%n
    if os.path.exists(out): continue
    os.makedirs('build',exist_ok=True)
    subprocess.run(['pico2wave','-l','en-US','-w','build/tts.wav','<speed level="112"><pitch level="96">%s</pitch></speed>'%t],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i','build/tts.wav','-af',
      'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
      'highpass=f=250,lowpass=f=6000,treble=g=3:f=2500,acompressor=threshold=-18dB:ratio=4:makeup=3','-ac','1','-ar','22050',out],check=True)
    print('voce',n)
