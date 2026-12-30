# Quiz timer sound: design

27 November 2026 · **Status: approved 27 November 2026**

## Why

You want the slide countdown to feel like Kahoot: music while the class thinks, and a cymbal when
time is up or you cut it short.

## Behaviour

| When | What happens |
| ---- | ------------ |
| **T** | countdown and music start |
| it reaches zero | music stops, cymbal, "TIME" stays up |
| **T** during the countdown | the same ending, early |
| **T** again | the timer is hidden |
| you leave the slide mid-count | everything stops silently |
| any countdown length | the music starts part-way in, so its end lands on zero |

It works wherever **T** works, in all three decks. Revealing an answer with → does not end the timer.

## Approaches

| Option | Trade-off |
| ------ | --------- |
| Original audio made by a script (**picked**) | free to ship, works offline, does not sound identical to Kahoot |
| Audio files you supply | any sound you have the right to use, but waits on you finding it |
| Kahoot's track from YouTube | not ours to ship, and downloading breaks YouTube's terms. Streaming it needs internet |

## How

`slides/present.js` plays `slides/assets/gameshow.mp3` (30.3 s) under the countdown and
`slides/assets/gong.mp3` (3 s) at the end. They replaced the script-made audio on 27 November 2026,
when you supplied your own files, so the gong stands in for the cymbal described above. To change a
sound, replace the file. A missing file leaves the timer working, silently.

The 30 s countdown starts a fraction of a second into the track and ends with it. The 45 s countdown
is longer than the track, so it starts about halfway through, then loops once through the whole track.
