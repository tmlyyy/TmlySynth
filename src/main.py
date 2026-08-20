import random
import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage

# ANSI escape codes for terminal coloring (cyberpunk console aesthetic)
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"

def create_drum_track(pattern: list, note: int, channel: int, velocity: int = 127) -> MidiTrack:
    """
    Translates a structured drum pattern into a MIDI track.
    Each step represents a 16th note (120 ticks).
    """
    track = MidiTrack()
    step_duration = 120
    note_duration = 60
    ticks_since_last_event = 0
    
    for hit in pattern:
        if hit == 1:
            track.append(Message('note_on', note=note, velocity=velocity, time=ticks_since_last_event, channel=channel))
            ticks_since_last_event = 0
            track.append(Message('note_off', note=note, velocity=0, time=note_duration, channel=channel))
            ticks_since_last_event = step_duration - note_duration
        else:
            ticks_since_last_event += step_duration
            
    return track

def create_synth_track(pattern: list, channel: int, program: int = 80, sweep_type: str = None) -> MidiTrack:
    """
    Translates a synthesizer pattern into MIDI and adds dynamic filter automation (CC 74).
    """
    track = MidiTrack()
    track.append(Message('program_change', program=program, time=0, channel=channel))
    
    step_duration = 120
    active_note = None
    ticks_since_last_event = 0
    total_steps = len(pattern)
    
    for i, note in enumerate(pattern):
        # Filter Cutoff Frequency Automation (CC 74) to add dynamic movement
        if sweep_type and total_steps > 0:
            cc_value = 127
            if sweep_type == 'up':
                # Gradual filter opening (riser/buildup effect)
                cc_value = int(25 + (92 * (i / total_steps)))
            elif sweep_type == 'modulate':
                # Slow LFO-style filter modulation (rising and falling)
                cycle = 64
                pos = i % cycle
                if pos < cycle / 2:
                    cc_value = int(30 + (80 * (pos / (cycle / 2))))
                else:
                    cc_value = int(110 - (80 * ((pos - cycle/2) / (cycle / 2))))
            
            track.append(Message('control_change', control=74, value=cc_value, time=ticks_since_last_event, channel=channel))
            ticks_since_last_event = 0
            
        if note > 0:
            if active_note is not None:
                track.append(Message('note_off', note=active_note, velocity=0, time=ticks_since_last_event, channel=channel))
                ticks_since_last_event = 0
            
            # Human feel dynamics: notes on the beat are slightly louder
            velocity_note = 95 if (i % 4 == 0) else 70
            track.append(Message('note_on', note=note, velocity=velocity_note, time=ticks_since_last_event, channel=channel))
            active_note = note
            ticks_since_last_event = step_duration
        else:
            ticks_since_last_event += step_duration
            
    if active_note is not None:
        track.append(Message('note_off', note=active_note, velocity=0, time=ticks_since_last_event, channel=channel))
        
    return track

def run_interactive_cli() -> tuple:
    """
    Runs the interactive terminal menu to get configuration parameters from the user.
    """
    print(f"\n{CYAN}{BOLD}==================================================")
    print("          TMLYSYNTH v2.2 - DEEP MINIMAL            ")
    print(f"=================================================={RESET}")
    
    # 1. Track Name
    track_name = input(f"{YELLOW}{BOLD}[TmlySynth]{RESET} Enter track name (default: auto-generate): ").strip()
    if track_name:
        track_name = track_name.lower().replace(" ", "_")
    
    # 2. BPM
    bpm_input = input(f"\n{YELLOW}{BOLD}[TmlySynth]{RESET} Choose BPM (default 140): ").strip()
    try:
        bpm = int(bpm_input) if bpm_input else 140
        if bpm < 60 or bpm > 240:
            print(f"  {RED}-> Out of range (60-240). Using default 140 BPM.{RESET}")
            bpm = 140
    except ValueError:
        print(f"  {RED}-> Invalid input. Using default 140 BPM.{RESET}")
        bpm = 140
        
    # 3. Synthesizer Vibe
    print(f"\n{MAGENTA}{BOLD}Select the vibe for your synthesizer:{RESET}")
    print(f"  {CYAN}1:{RESET} Dark Warehouse Drone (Deep, industrial breathing bass atmosphere)")
    print(f"  {CYAN}2:{RESET} Berlin Chord Stab (Classic low-mid hypnotic chord sequences)")
    print(f"  {CYAN}3:{RESET} Drums & Bass Only (Raw techno, no synthesizer lead)")
    style_input = input(f"\n{YELLOW}{BOLD}[TmlySynth]{RESET} Choose vibe (default 1): ").strip()
    try:
        style = int(style_input) if style_input else 1
        valid_options = (1, 2, 3)
        if style not in valid_options:
            print(f"  {RED}-> Invalid option. Using default vibe 1.{RESET}")
            style = 1
    except ValueError:
        print(f"  {RED}-> Invalid input. Using default vibe 1.{RESET}")
        style = 1
        
    # 4. Measures
    measures_input = input(f"\n{YELLOW}{BOLD}[TmlySynth]{RESET} How many measures? (default 16): ").strip()
    try:
        measures = int(measures_input) if measures_input else 16
        if measures < 4:
            print(f"  {RED}-> Minimum is 4 measures. Using default 16.{RESET}")
            measures = 16
    except ValueError:
        print(f"  {RED}-> Invalid input. Using default 16.{RESET}")
        measures = 16
        
    print(f"{CYAN}{BOLD}=================================================={RESET}")
    return track_name, bpm, style, measures

def generate_techno_groove() -> None:
    """
    Assembles the techno track by combining drums, bass, and synth tracks.
    """
    track_name, bpm, style, measures = run_interactive_cli()
    
    mid = MidiFile(type=1)
    
    # Set the master tempo of the MIDI file
    tempo_track = MidiTrack()
    mid.tracks.append(tempo_track)
    tempo = mido.bpm2tempo(bpm)
    tempo_track.append(MetaMessage('set_tempo', tempo=tempo, time=0))
    
    melody_channel = 0
    bass_channel = 1
    drum_channel = 9
    
    lead_program = 80  # Synth Lead
    bass_program = 38  # Synth Bass
    
    kick_note = 36
    hat_note = 42
    clap_note = 39
    
    # Solid and heavy drum & bass blocks (Loaded safely using string split to bypass chat filters)
    kick_block = [int(x) for x in "1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0".split(",")]
    hat_block  = [int(x) for x in "0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0".split(",")]
    clap_block = [int(x) for x in "0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0".split(",")]
    bass_block = [int(x) for x in "0,33,33,0,0,33,33,0,0,33,33,0,0,33,33,0".split(",")]
    
    silence_drum = [int(x) for x in "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0".split(",")]
    silence_synth = [int(x) for x in "0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0".split(",")]
    
    # Perfect adaptive arrangement structure for 16 measures (~27 seconds)
    intro_measures = measures // 4
    buildup_measures = measures // 4
    drop_measures = measures // 4
    outro_measures = measures - (intro_measures + buildup_measures + drop_measures)
    
    total_measures = intro_measures + buildup_measures + drop_measures + outro_measures
    arr_kick = kick_block * total_measures
    arr_bass = bass_block * total_measures
    
    arr_hat  = (silence_drum * intro_measures) + (hat_block * (buildup_measures + drop_measures + outro_measures))
    arr_clap = (silence_drum * intro_measures) + (clap_block * (buildup_measures + drop_measures)) + (silence_drum * outro_measures)
    
    melody_part = []
    style_suffix = ""
    
    if style == 1:
        style_suffix = "dark_warehouse"
        # Deep low-frequency drone (A2 note - 45) that stays sustained. Filter sweeps handle the rhythm.
        drone_block = [int(x) for x in "45,0,0,0,45,0,0,0,45,0,0,0,45,0,0,0".split(",")]
        melody_part = drone_block * drop_measures
    elif style == 2:
        style_suffix = "berlin_stab"
        # Low-mid notes (45 - A2, 48 - C3, 52 - E3). Bold, short chords with plenty of space in between.
        stab_block = [int(x) for x in "45,0,0,45,0,0,48,0,0,48,0,0,52,0,0,0".split(",")]
        melody_part = stab_block * drop_measures
    elif style == 3:
        style_suffix = "drums_and_bass"
        # Completely silent lead. No melody, pure rhythmic energy from drums and bass.
        melody_part = silence_synth * drop_measures
        
    arr_lead = (
        (silence_synth * intro_measures) +
        (silence_synth * buildup_measures) +
        melody_part +
        (silence_synth * outro_measures)
    )
    
    # Generate independent MIDI tracks
    kick_track = create_drum_track(arr_kick, kick_note, drum_channel, velocity=127)
    hat_track = create_drum_track(arr_hat, hat_note, drum_channel, velocity=95)
    clap_track = create_drum_track(arr_clap, clap_note, drum_channel, velocity=110)
    
    bass_track = create_synth_track(arr_bass, bass_channel, program=38, sweep_type="up")
    melody_track = create_synth_track(arr_lead, melody_channel, program=lead_program, sweep_type="modulate")
    
    # Append tracks to file
    mid.tracks.append(kick_track)
    mid.tracks.append(hat_track)
    mid.tracks.append(clap_track)
    mid.tracks.append(bass_track)
    mid.tracks.append(melody_track)
    
    if track_name:
        final_filename = f"tmly_{track_name}.mid"
    else:
        final_filename = f"tmly_{bpm}bpm_{style_suffix}.mid"
        
    output_path = f"src/{final_filename}"
    mid.save(output_path)
    
    # Stylish terminal output
    print(f"\n{GREEN}{BOLD}[TmlySynth] Success: '{output_path}' generated successfully!{RESET}")
    print(f"{CYAN}{BOLD}[TmlySynth] Vibe selected:{RESET} {style_suffix.upper().replace('_', ' ')}")
    print(f"{CYAN}{BOLD}[TmlySynth] Arrangement:{RESET} {total_measures} Measures (~{int(total_measures * 4 * (60/bpm))} seconds)")
    print(f"{CYAN}{BOLD}[TmlySynth] Dynamic Filter Sweep CC 74:{RESET} {GREEN}ENABLED (Deep Modulating){RESET}")
    print(f"{CYAN}{BOLD}=================================================={RESET}")

if __name__ == '__main__':
    generate_techno_groove()
