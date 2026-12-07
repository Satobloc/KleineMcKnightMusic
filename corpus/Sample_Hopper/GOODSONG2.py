## GOOD SONG v2 — actual form: verse / chorus / bridge / outro
## HOOK= same melodic + drum tag every chorus. Resolution = B (V) -> Em (i).
use_bpm 90

# THE SONG FORM. Each entry = one 4-beat harmonic slot.
# Chorus always lands on :B2 (the dominant) — that's what makes it PULL
# back into the next section instead of just... continuing.
song_form = [
  # intro — just the tonic, letting the pad establish "home"
  {section: :intro,  chord: :D3},
  {section: :intro,  chord: :D3},
  # verse A — original progression, calm stepwise melody
  {section: :verseA, chord: :D3},
  {section: :verseA, chord: :A3},
  {section: :verseA, chord: :b2},
  {section: :verseA, chord: :fs3},
  {section: :verseA, chord: :G3},
  {section: :verseA, chord: :D3},
  {section: :verseA, chord: :G2},
  {section: :verseA, chord: :A3},
  # chorus 1 — THE HOOK. Same motif + drum tag every single time.
  {section: :chorus, chord: :c3},  # CanonC C – G – Am – Em – F – C – F – G.
  {section: :chorus, chord: :e3},  # CanonD D – A – Bm – F♯m – G – D – G – A
  {section: :chorus, chord: :Fs3},
  {section: :chorus, chord: :e2},   # dominant — pulls back to Em
  {section: :chorus, chord: :Fs3},
  # verse B — same shape as verse A, but swaps G for Am: development,
  # not repetition. Ear recognizes it as "verse" but knows it moved.
  {section: :verseB, chord: :a3},
  {section: :verseB, chord: :e3},
  {section: :verseB, chord: :A2},
  {section: :verseB, chord: :D3},
  # chorus 2 — HOOK returns, identical. This is what makes it a hook.
  {section: :chorus, chord: :c3},  # CanonC C – G – Am – Em – F – C – F – G.
  {section: :chorus, chord: :e3},  # CanonD D – A – Bm – F♯m – G – D – G – A
  {section: :chorus, chord: :Fs3},
  {section: :chorus, chord: :e2},   # dominant — pulls back to Em
  {section: :chorus, chord: :Fs3},
  # bridge — new material, sparse texture, sits on tension (no resolve yet)
  {section: :bridge, chord: :C3},
  {section: :bridge, chord: :A2},
  {section: :bridge, chord: :B2},
  {section: :bridge, chord: :B2},
  # chorus 3 — HOOK returns again, now landing harder after the bridge's absence
  {section: :chorus, chord: :c3},  # CanonC C – G – Am – Em – F – C – F – G.
  {section: :chorus, chord: :e3},  # CanonD D – A – Bm – F♯m – G – D – G – A
  {section: :chorus, chord: :Fs3},
  {section: :chorus, chord: :e2},   # dominant — pulls back to Em
  {section: :chorus, chord: :Fs3},
  # outro — verse motif returns thinned out ("coming home"), final B -> Em cadence
  {section: :outro,  chord: :E3},
  {section: :outro,  chord: :B2},
  {section: :outro,  chord: :E3},
]

# HARMONY CLOCK — steps through the form, one slot per pass.
live_loop :harmony do
  slot = song_form.tick(:step)
  set :section, slot[:section]
  set :chord_root, slot[:chord]
  sleep 4
end

# DRUMS — density and feel change per section instead of staying static.
live_loop :drums, sync: :harmony do
  section = get(:section) || :intro
  case section
  when :intro
    sample :drum_cymbal_closed, amp: 0.15
    sleep 2
    sample :drum_cymbal_closed, amp: 0.15
    sleep 2
  when :verseA, :verseB
    4.times do
      sample :bd_haus, amp: 0.8
      sleep 0.5
      sample :drum_cymbal_closed, amp: 0.25
      sleep 0.5
      sample :sn_dolf, amp: 0.55
      sleep 0.5
      sample :drum_cymbal_closed, amp: 0.25
      sleep 0.5
    end
  when :chorus
    # the drum "tag" — a fixed accent that only ever plays at chorus.
    # This is the beat-hook: the ear learns "this sound = chorus incoming."
    sample :drum_cymbal_open, amp: 0.4, rate: 1.2
    sample :elec_blip, amp: 0.5
    4.times do
      sample :bd_haus, amp: 1.0
      sleep 0.5
      sample :drum_cymbal_closed, amp: 0.35
      sleep 0.5
      sample :sn_dolf, amp: 0.75
      sleep 0.5
      sample :drum_cymbal_closed, amp: 0.35
      sleep 0.5
    end
  when :bridge
    2.times do
      sample :bd_haus, amp: 0.5
      sleep 1
      sample :drum_cymbal_closed, amp: 0.15
      sleep 1
    end
  when :outro
    sample :drum_cymbal_closed, amp: 0.15
    sleep 4
  end
end

# BASS — root of whatever chord is active, held under everything.
live_loop :bass, sync: :harmony do
  use_synth :dpulse
  root = get(:chord_root) || :D3
  section = get(:section) || :intro
  release_len = section == :outro ? 4.5 : 3.8
  with_fx :lpf, cutoff: 90, res: 0.3 do
    play root, release: release_len, depth: 1.5, divisor: 0.8, amp: 0.7
  end
  sleep 4
end

# MELODY — different motif shape per section. Chorus motif is FIXED
# (same rhythm, same contour) every time it plays — that's the hook.
live_loop :melody, sync: :harmony do
  use_synth :mod_pulse
  root = get(:chord_root) || :D3
  section = get(:section) || :intro
  notes = scale(root, :minor, num_octaves: 2)
  
  with_fx :reverb, room: 0.6, mix: 0.25 do
    case section
    when :intro
      # silence — let the pad breathe, nothing competing yet
    when :verseA
      [0, 2, 4, 2].each { |deg| play notes[deg], release: 0.9, amp: 0.45; sleep 1 }
    when :verseB
      # developed: swaps the top note for the 6th degree instead of the 5th
      [0, 2, 5, 4].each { |deg| play notes[deg], release: 0.9, amp: 0.45; sleep 1 }
    when :chorus
      # THE HOOK — short-short-long-leap. Identical every occurrence.
      play notes[4], release: 0.4, amp: 0.55; sleep 0.5
      play notes[4], release: 0.4, amp: 0.55; sleep 0.5
      play notes[7], release: 0.8, amp: 0.6;  sleep 1
      play notes[4], release: 1.6, amp: 0.55; sleep 2
    when :bridge
      # sparse and held — deliberate contrast/tension before the hook returns
      play notes[4], release: 3.5, amp: 0.4
      sleep 4
    when :outro
      # verse motif, thinned — signals "we're coming home"
      [0, 2].each { |deg| play notes[deg], release: 1.5, amp: 0.35; sleep 2 }
    end
  end
  sleep 1
end

# PAD — sustained triad under everything; longer release at the very end
# for a real landing instead of just cutting off.
live_loop :pad, sync: :harmony do
  root = get(:chord_root) || :D3
  section = get(:section) || :intro
  release_len = section == :outro ? 6 : 4
  play_chord chord(root, :major7), release: release_len, amp: 0.32, attack: 1
  sleep 4
end