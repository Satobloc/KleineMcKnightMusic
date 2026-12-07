# ------------------------------------------------------------
# E-GIRLS / CANON EXPERIMENT
# Working title: "Borrowed Gravity"
# 96 BPM | E-centred, minor/major ambiguity
#
# Canon influence: delayed, overlapping fragments — not a
# literal Pachelbel progression.
#
# E-Girls influence: E5 -> F#5 -> G5, treated as a launch
# sequence that opens into a wider harmonic landscape.
#
# Each form entry is one 4-beat bar.
# ------------------------------------------------------------

use_bpm 96

# Chord voicings are intervals above the root:
# minor 9, major 7, suspended 2, power chord, dominant 7.

song_form = [

  # INTRO — establish a center, but don't explain everything yet
  {section: :intro, root: note(:e3), bass: note(:e1), tones: [0, 3, 7, 14] },
  {section: :intro, root: note(:e3), bass: note(:e1), tones: [0, 7, 12] },

  # VERSE A — a moving bass line under a relatively stable E-minor world
  {section: :verseA, root: note(:e3), bass: note(:e2), tones: [0, 3, 7, 14]},
  {section: :verseA, root: note(:c3), bass: note(:e2), tones: [0, 4, 7, 11]},
  {section: :verseA, root: note(:g3), bass: note(:g2), tones: [0, 2, 7, 14]},
  {section: :verseA, root: note(:d3), bass: note(:fs2), tones: [0, 4, 7, 14]},
  {section: :verseA, root: note(:e3), bass: note(:e2), tones: [0, 3, 7, 14]},
  {section: :verseA, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :verseA, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :verseA, root: note(:b2), bass: note(:b1), tones: [0, 4, 7, 10, 14]},

  # LIFT — the E-Girls rise, but don't resolve immediately
  {section: :lift, root: note(:e3), bass: note(:e2), tones: [0, 7, 12]},
  {section: :lift, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :lift, root: note(:g3), bass: note(:g2), tones: [0, 7, 12]},
  {section: :lift, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # CHORUS — the hook rides the rising progression, then slips sideways
  {section: :chorus, root: note(:e3), bass: note(:e2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:g3), bass: note(:g2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:d3), bass: note(:fs2), tones: [0, 4, 7, 14]},
  {section: :chorus, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :chorus, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 4, 7, 10, 14]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # VERSE B — familiar shape, altered harmonic footing
  {section: :verseB, root: note(:e3), bass: note(:e2), tones: [0, 3, 7, 14]},
  {section: :verseB, root: note(:g3), bass: note(:b1), tones: [0, 4, 7, 14]},
  {section: :verseB, root: note(:d3), bass: note(:d2), tones: [0, 2, 7, 14]},
  {section: :verseB, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :verseB, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :verseB, root: note(:g3), bass: note(:g2), tones: [0, 2, 7, 14]},
  {section: :verseB, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :verseB, root: note(:b2), bass: note(:b1), tones: [0, 4, 7, 10, 14]},

  # SECOND LIFT — shorter-feeling because the listener knows the trick
  {section: :lift, root: note(:e3), bass: note(:e2), tones: [0, 7, 12]},
  {section: :lift, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :lift, root: note(:g3), bass: note(:g2), tones: [0, 7, 12]},
  {section: :lift, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # CHORUS 2 — same hook, same contour, more weight
  {section: :chorus, root: note(:e3), bass: note(:e2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:g3), bass: note(:g2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:d3), bass: note(:fs2), tones: [0, 4, 7, 14]},
  {section: :chorus, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :chorus, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 4, 7, 10, 14]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # BRIDGE — strip away the obvious pulse; hold the question open
  {section: :bridge, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :bridge, root: note(:d3), bass: note(:d2), tones: [0, 2, 7, 14]},
  {section: :bridge, root: note(:e3), bass: note(:b1), tones: [0, 3, 7, 14]},
  {section: :bridge, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :bridge, root: note(:g3), bass: note(:g2), tones: [0, 4, 7, 11]},
  {section: :bridge, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # FINAL CHORUS — the hook returns with the most accumulated energy
  {section: :chorus, root: note(:e3), bass: note(:e2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:fs3), bass: note(:fs2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:g3), bass: note(:g2), tones: [0, 7, 12]},
  {section: :chorus, root: note(:d3), bass: note(:fs2), tones: [0, 4, 7, 14]},
  {section: :chorus, root: note(:c3), bass: note(:c2), tones: [0, 4, 7, 11]},
  {section: :chorus, root: note(:a2), bass: note(:a1), tones: [0, 3, 7, 10]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 4, 7, 10, 14]},
  {section: :chorus, root: note(:b2), bass: note(:b1), tones: [0, 5, 7, 10]},

  # OUTRO — let the tonic arrive, but leave some air around it
  {section: :outro, root: note(:e3), bass: note(:e2), tones: [0, 3, 7, 14]},
  {section: :outro, root: note(:e3), bass: note(:b1), tones: [0, 7, 12]},
  {section: :outro, root: note(:e3), bass: note(:e2), tones: [0, 3, 7, 14]}
]


# ------------------------------------------------------------
# CONDUCTOR — one bar at a time
# ------------------------------------------------------------

last_section = nil
section_bar = 1

live_loop :conductor, delay: 0.5 do
  slot = song_form.tick(:form)

  if slot[:section] == last_section
    section_bar = section_bar + 1
  else
    section_bar = 1
    last_section = slot[:section]
  end

  set :section, slot[:section]
  set :section_bar, section_bar
  set :root, slot[:root]
  set :bass_root, slot[:bass]
  set :tones, slot[:tones]

  cue :bar
  sleep 4
end


# ------------------------------------------------------------
# DRUMS — a pulse that breathes, skips, and occasionally stumbles
# ------------------------------------------------------------

live_loop :drums do
  sync :bar

  section = get(:section)
  bar = get(:section_bar)

  case section

  when :intro
    # Not quite a beat yet.
    8.times do |i|
      if i == 0 || i == 5
        sample :drum_cymbal_closed, amp: 0.10, rate: 0.75
      end
      sleep 0.5
    end

  when :verseA, :verseB
    8.times do |i|
      sample :bd_haus, amp: 0.62 if i == 0 || i == 5
      sample :sn_dolf, amp: 0.42 if i == 4
      sample :drum_cymbal_closed, amp: (i.even? ? 0.17 : 0.10), rate: 1.1
      sample :elec_tick, amp: 0.10, rate: 1.5 if i == 3 && bar.even?
      sleep 0.5
    end

  when :lift
    8.times do |i|
      sample :bd_haus, amp: 0.65 + (bar * 0.08) if i == 0
      sample :sn_dolf, amp: 0.45 + (bar * 0.06) if i == 4
      sample :drum_cymbal_closed, amp: 0.18 + (bar * 0.025)
      sample :elec_tick, amp: 0.14, rate: 2 if i == 7
      sleep 0.5
    end

  when :chorus
    8.times do |i|
      sample :bd_haus, amp: 0.95 if i == 0 || i == 4
      sample :sn_dolf, amp: 0.72 if i == 2 || i == 6
      sample :drum_cymbal_closed, amp: 0.25, rate: (i.odd? ? 1.2 : 0.9)
      sample :elec_blip, amp: 0.18, rate: 1.5 if i == 7
      sleep 0.5
    end

  when :bridge
    # Half-time impression, with room for the other parts to breathe.
    8.times do |i|
      sample :bd_haus, amp: 0.42 if i == 0
      sample :drum_cymbal_closed, amp: 0.10 if i == 4
      sample :elec_blip, amp: 0.13, rate: 0.65 if i == 7
      sleep 0.5
    end

  when :outro
    8.times do |i|
      sample :drum_cymbal_closed, amp: 0.10 if i == 0 || i == 4
      sleep 0.5
    end
  end
end


# ------------------------------------------------------------
# BASS — not just a sustained root: a little movement inside the bar
# ------------------------------------------------------------

live_loop :bass do
  sync :bar

  root = get(:bass_root)
  section = get(:section)

  use_synth :fm

  with_fx :lpf, cutoff: 78 do
    if section == :bridge
      play root, release: 2.8, depth: 1.2, divisor: 2, amp: 0.48
      sleep 3
      play root + 7, release: 0.7, amp: 0.28
      sleep 1
    else
      play root, release: 1.15, depth: 1.3, divisor: 2, amp: 0.68
      sleep 1.5
      play root + 7, release: 0.55, amp: 0.38
      sleep 0.5
      play root + 12, release: 0.65, amp: 0.36
      sleep 1
      play root + 7, release: 0.65, amp: 0.40
      sleep 1
    end
  end
end


# ------------------------------------------------------------
# PAD — slow harmonic color, with a controlled lift
# ------------------------------------------------------------

live_loop :pad do
  sync :bar

  root = get(:root)
  tones = get(:tones)
  section = get(:section)
  bar = get(:section_bar)

  amp = case section
        when :intro then 0.16
        when :verseA, :verseB then 0.20
        when :lift then 0.19 + (bar * 0.055)
        when :chorus then 0.29
        when :bridge then 0.17
        when :outro then 0.19
        else 0.20
        end

  release_len = section == :outro ? 6 : 4.4

  with_fx :reverb, room: 0.85, mix: 0.38 do
    with_fx :lpf, cutoff: (section == :bridge ? 78 : 105) do
      use_synth :prophet
      play_chord tones.map { |interval| root + interval },
        attack: (section == :lift ? 1.2 : 0.45),
        release: release_len,
        amp: amp,
        cutoff: 90
    end
  end

  sleep 4
end


# ------------------------------------------------------------
# LEAD — one coherent melodic language, not a new scale every bar
# ------------------------------------------------------------

live_loop :lead do
  sync :bar

  section = get(:section)
  bar = get(:section_bar)

  use_synth :pluck

  with_fx :reverb, room: 0.65, mix: 0.27 do
    with_fx :echo, phase: 0.375, decay: 2, mix: 0.18 do

      case section

      when :intro
        if bar == 1
          play note(:b4), release: 1.2, amp: 0.30
          sleep 2
          play note(:g4), release: 1.4, amp: 0.28
          sleep 2
        else
          sleep 4
        end

      when :verseA
        phrases = [
          [[note(:e4), 1], [note(:g4), 0.5], [note(:b4), 0.5],
           [note(:d5), 1], [note(:b4), 1]],

          [[note(:a4), 0.5], [note(:b4), 0.5], [note(:d5), 1],
           [note(:c5), 0.5], [note(:b4), 0.5], [note(:g4), 1]],

          [[note(:e4), 0.5], [note(:g4), 0.5], [note(:a4), 1],
           [note(:b4), 1], [note(:d5), 1]],

          [[note(:c5), 0.5], [note(:b4), 0.5], [note(:a4), 1],
           [note(:fs4), 1], [note(:e4), 1]]
        ]

        phrase = phrases[bar % phrases.length]
        phrase.each do |n, duration|
          play n, release: duration * 0.8, amp: 0.43
          sleep duration
        end

      when :verseB
        phrases = [
          [[note(:e4), 0.5], [note(:g4), 0.5], [note(:b4), 1],
           [note(:d5), 0.5], [note(:e5), 0.5], [note(:b4), 1]],

          [[note(:a4), 1], [note(:c5), 0.5], [note(:d5), 0.5],
           [note(:b4), 1], [note(:g4), 1]],

          [[note(:fs4), 0.5], [note(:a4), 0.5], [note(:d5), 1],
           [note(:c5), 1], [note(:a4), 1]],

          [[note(:g4), 1], [note(:b4), 0.5], [note(:d5), 0.5],
           [note(:e5), 1], [note(:d5), 1]]
        ]

        phrase = phrases[bar % phrases.length]
        phrase.each do |n, duration|
          play n, release: duration * 0.8, amp: 0.43
          sleep duration
        end

      when :lift
        # A rising phrase that withholds its final answer.
        lift_phrases = [
          [[note(:b4), 1], [note(:d5), 1], [note(:e5), 1], [note(:fs5), 1]],
          [[note(:a4), 0.5], [note(:b4), 0.5], [note(:d5), 1],
           [note(:e5), 1], [note(:g5), 1]],
          [[note(:b4), 0.5], [note(:d5), 0.5], [note(:e5), 1],
           [note(:g5), 1], [note(:a5), 1]],
          [[note(:fs5), 0.5], [note(:e5), 0.5], [note(:d5), 1],
           [note(:b4), 1], [note(:b4), 1]]
        ]

        lift_phrases[bar % 4].each do |n, duration|
          play n, release: duration * 0.9, amp: 0.50 + (bar * 0.025)
          sleep duration
        end

      when :chorus
        # THE HOOK:
        # short-short / rising leap / held note
        # followed by a falling answer.
        hook_a = [
          [note(:b4), 0.5], [note(:b4), 0.5],
          [note(:d5), 1], [note(:e5), 1], [note(:g5), 1]
        ]

        hook_b = [
          [note(:fs5), 0.5], [note(:e5), 0.5],
          [note(:d5), 1], [note(:b4), 1]
        ]

        if bar % 4 == 0 || bar % 4 == 2
          hook_a.each do |n, duration|
            play n, release: duration * 0.85, amp: 0.62
            sleep duration
          end
        else
          hook_b.each do |n, duration|
            play n, release: duration * 0.85, amp: 0.58
            sleep duration
          end
          sleep 1
        end

      when :bridge
        case bar
        when 0
          play note(:g5), release: 2.5, amp: 0.35
          sleep 3
          play note(:e5), release: 0.8, amp: 0.22
          sleep 1
        when 1
          sleep 1
          play note(:fs5), release: 1.8, amp: 0.28
          sleep 2
          play note(:e5), release: 0.7, amp: 0.20
          sleep 1
        when 2
          play note(:b4), release: 3, amp: 0.32
          sleep 4
        else
          sleep 4
        end

      when :outro
        if bar == 0
          play note(:g4), release: 1.5, amp: 0.32
          sleep 2
          play note(:e4), release: 1.5, amp: 0.30
          sleep 2
        elsif bar == 1
          play note(:b4), release: 2, amp: 0.25
          sleep 4
        else
          play note(:e4), release: 3.5, amp: 0.30
          sleep 4
        end
      end
    end
  end
end


# ------------------------------------------------------------
# SHADOW LINE — the Canon idea, but fragmentary and delayed
# It imitates pieces of the lead rather than copying whole phrases.
# ------------------------------------------------------------

live_loop :shadow do
  sync :bar

  section = get(:section)
  bar = get(:section_bar)

  use_synth :pluck

  sleep 2

  with_fx :reverb, room: 0.8, mix: 0.4 do
    with_fx :echo, phase: 0.5, decay: 3, mix: 0.28 do

      if section == :chorus
        # A delayed answer, lower and quieter than the main hook.
        play note(:e4), release: 0.65, amp: 0.22
        sleep 0.5
        play note(:g4), release: 0.65, amp: 0.20
        sleep 0.5
        play note(:b4), release: 1.0, amp: 0.22
        sleep 1

      elsif section == :verseA || section == :verseB
        if bar.odd?
          play note(:b3), release: 1.0, amp: 0.16
          sleep 1
          play note(:e4), release: 1.0, amp: 0.18
          sleep 1
        else
          sleep 2
        end

      elsif section == :lift
        play note(:b3) + (bar * 2), release: 0.7, amp: 0.20
        sleep 0.5
        play note(:d4) + (bar * 2), release: 0.7, amp: 0.20
        sleep 1.5

      else
        sleep 2
      end
    end
  end
end


# ------------------------------------------------------------
# LITTLE GLITCHES — punctuation, not a permanent texture
# ------------------------------------------------------------

live_loop :flickers do
  sync :bar

  section = get(:section)
  bar = get(:section_bar)

  if section == :lift && bar >= 2
    sample :elec_blip, rate: (bar.even? ? 1.7 : 0.8), amp: 0.22
    sleep 1.5
    sample :elec_tick, rate: 2.5, amp: 0.13
    sleep 2.5

  elsif section == :chorus && bar == 7
    # A tiny fill at the end of the phrase.
    sleep 2.5
    sample :elec_blip, rate: 0.7, amp: 0.18
    sleep 0.25
    sample :elec_blip, rate: 1.2, amp: 0.20
    sleep 0.25
    sample :elec_blip, rate: 1.8, amp: 0.22
    sleep 1

  elsif section == :bridge
    # A little distant, almost accidental signal.
    sample :elec_tick, rate: 0.55, amp: 0.09 if bar == 0 || bar == 3
    sleep 4

  else
    sleep 4
  end
end

