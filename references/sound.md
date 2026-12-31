# Sound: real recordings only

- Good sources: Wikimedia Commons (check each licence), CC0 effects libraries on archive.org. BigSoundBank's robots.txt forbids automated downloads. List the files and get a yes before downloading.
- Match the recording to the object: a real V12 for a V12 car, a real Defender for the SUV.
- Allowed edits: cut, fade, level, pan, pitch or speed, EQ, and echo made from a real recorded tail.
- Drive car sound from shot data: distance gives level, delay (d / 343 s), Doppler and air loss; screen position gives pan.
- Layer engine, exhaust, tyres and wind. Vary the section used so no loop is heard.
- Sync hits by frame: sample = frame / fps x 48000. Sharp hits should be within 0.1 frame.
- Measure: `ffmpeg -i mix.wav -af ebur128=peak=true -f null -`. Look for clicks at cuts, unwanted silence and clipping.
- You cannot hear the result. Say so and ask the user to listen once.
