---
title: "Towards real-time modalities for brain interfacing"
date: 2026-12-08
type: writeup
author:
  - Vikshar Rajesh
description: Real-time Triton kernels for beamforming and bubble detection for transcranial ultrasound localization microscopy data
hero: tbd
hero-alt: alt tbd
bibliography: refs.bib
draft: true
---

for the hero: some type of real time visualization of the beamforming/bubble tracking with real data? don't know what that would require

(one idea: hero: ~12 s looping video. 1. faint head outline and probe, pulses go in, a box lights up (drawn) -> 2. inside the box, one real frame: tissue fades, bubbles appear -> 3. bubbles leave trails that build up into the vessels, with a counter of frames and ms per frame against 4.5. data: our tracks from all 216 recordings in `echobubbles/sample_ultratrace.h5`, `pipeline.py` + `tracker.py`)

*This work is based off of Aleph Neuro's [work](https://alephneuro.com/blog/ultrasound-brain) on non-invasive imaging of the brain utilizing ultrasound. The results from this work would not be possible without the data shared by Aleph.*

Every thought moves blood. When neurons fire, blood flow around them rises, which is called the hemodynamic response [@attwell2002], so a system that can follow blood can follow brain activity. Ultrasound can do this across a large part of the brain, in fine detail, without surgery or an MRI machine [@aleph2026]. That makes it an exciting candidate for a general-purpose mind interface.

This summer, Aleph Neuro shared what is, to their knowledge, the most detailed vascular image of a living human brain [@aleph2026]. Through an intact skull, you can observe the blood flow through vessels within the brain. This was achieved by injecting sulfur hexafluoride contrast agents (tiny gas bubbles) into the bloodstream and subsequently imaging the brain using the Butterfly ultrasound-on-a-chip [@rothberg2021]. While this is an amazing step forward, the image was only created by beamforming the raw ultrasound data after a full scan was completed. That works for a picture, but not for an interface. An interface needs to see blood move as it happens, not after the scan is over.

To work towards this goal, I built a pipeline that turns raw ultrasound into moving bubbles in real time. It runs on a laptop's RTX 5060 [^gpu] at 323 frames per second (3.10 ms) [^speed], faster than the 222 frames per second (4.50 ms) Aleph's scanner records at.

[^gpu]: The portable version of the card, in an HP Omen Transcend 14. The implementation is limited to 75 W and not overclocked. It has 3,328 CUDA cores and 8 GB of GDDR7 video memory, and measures 17.2 TFLOP/s in 32-bit, 0.29 in 64-bit, and 368 GB/s from its 8 GB of GDDR7 memory.

[^speed]: Average 3.10 ms\
    p95 4.2 ms\
    p99 4.9 ms\
    Range 1.1–14.1 ms

## From Ultrasound to Bubbles

### Ultrasound and Delay-And-Sum Beamforming

Ultrasound works by sending out an acoustic pulse that's then reflected back into the source by the internal structures of whatever you're ultrasounding. The output of the ultrasound machine (in this case the Butterfly chip) is a set of recordings that encode what each ultrasound sensor heard over time after it sent out the pulse. There are many ways to turn this into an image, but the method I use is referred to as delay and sum beamforming.

![Delay and sum for two pixels: one on a bubble, one with nothing in it. An echo from the bubble reaches each sensor at a slightly different time. Shifted by the delays for the bubble's pixel, the echoes line up and add to a large sum. Shifted by the delays for the empty pixel, they don't. Nine sensors are drawn, spread across a row of 134, and the echoes are drawn, not recorded.](delay-and-sum.svg){#fig:das}

Delay and sum works by "guessing"; you select a pixel and then work backwards to see when an echo from that spot would have reached each sensor. When you read each sensor's signal at that moment and add them up, you can tell if a structure exists there or not by seeing if the sum is a large value. In the case where there isn't anything there, the sensor readings should mostly cancel out yielding a low sum (@fig:das). Algorithmically, it looks like this

```algorithm
input: s_{a,n}, the complex (IQ) signal at sensor n after pulse a
input: t_a(p), the time for pulse a to reach pixel p
input: sensor positions r_n, speed of sound c, pulse frequency f_0
output: *img*, one complex value per pixel

for each pixel p  
    for each pulse a and sensor n
        \tau <- t_a(p) + |p - r_n| / c  // time out, then back
        x_{a,n} <- s_{a,n}(\tau) e^{2\pi i f_0 \tau}[^phase]
        w_n <- weight of sensor n for pixel p[^weight]
    *img*(p) <- \sum_{a,n} w_n x_{a,n}  // its magnitude is the brightness
```
: delay and sum for one frame {#alg:das}

[^phase]: Undoes the phase each echo picked up on its way, so they add up instead of cancelling.
[^weight]: Sensors far to the side are less sensitive to this pixel, so they count for less.

Doing this for every pixel gives one image per frame. This also lends itself well to a GPU implementation: every pixel is independent and doesn't depend on a previous one so it can be computed fully in parallel.

#### Aside: Image production without beamforming

When looking at the way delay and sum works, I noticed that "guessing and checking" every pixel felt wasteful. The ultrasound sensors record a mix of tissue, sensor noise, and the actual blood movement (bubbles), and I had that data frame by frame. I thought that subtracting one frame from the next would cancel out tissue (since tissue is stationary and has little movement between frames). Noise doesn't cancel, but noise is random from frame to frame, meaning that any coherent movement should be bubbles. When implementing, what was left after subtracting was too close to noise to pick out bubbles, meaning that extracting bubble movement without beamforming isn't possible in this method.

### From image to bubbles

Beamforming provides an image that's still mostly tissue, so it takes a few more steps to get to bubbles and bubble movement.

#### Filtering out tissue

As mentioned in the aside, tissue looks almost the same from frame to frame while bubbles move. I use singular value decomposition (SVD) to split the past frames into patterns, ordered from strongest to weakest (@fig:svd). The strongest are mostly tissue, so the first version removes the top 13 [^filter].

![The last 64 frames as a matrix $M$, split by singular value decomposition: $M = U \Sigma V^H$. The columns of $U$ are the patterns, $\Sigma$ is how strong each one is, and the rows of $V^H$ are how much of each is in every frame. Drag along the bars to take out the strongest. Circles mark bubbles tracked by Aleph Neuro, whose data this is [@aleph2026].](tissue-filter.html){#fig:svd}

Aleph's pipeline can look at the full recording at once. In real time, the rest of the scan hasn't happened yet, so mine only uses the last 64 frames, about 0.3 seconds.

[^filter]: Tested on one slice of three recordings. Just subtracting frames found 2% of the positions Aleph tracked, while this found 69%. Removing 10 or 16 patterns instead of 13 found 49% and 66%.

#### Detecting and tracking bubbles

With tissue gone, bubbles show up as bright spots, but so does some of the noise. The pipeline identifies bubbles by scoring each spot by how far it stands out from the background, keeping ones above a cutoff. Bubbles tend to score high, while noise scores low. Like the filter, this only uses past frames: the background is a running average and the cutoff is derived from taking all the scores from the last 64 frames and sorting them from highest to lowest. This gives a curve with a few high scores that drop into a long tail of noise, and the cutoff is the sharpest bend after the top 5% of scores, which in practice is almost always right at 5% (@fig:detect) [^cutoff]. The pipeline then links spots from frame to frame to get each bubble's path. A track needs at least 5 detections to count, which gets rid of most one-off noise.

![Spots in the newest frame, scored by how far they stand out. The curve is the 1,000 highest scores from the last 64 frames, and its dots are the spots in this frame, with the highest shown close up. Drag along it to move the cutoff; the small mark is where the pipeline puts it. Circles are the spots above it. Data from Aleph Neuro [@aleph2026].](detection.html){#fig:detect}

[^cutoff]: Tested on one slice of three recordings, this found 69% of the positions Aleph tracked, compared to 70% with their full-recording detector. The final pipeline updates the cutoff every 4th frame to save time.

### Scoring Results

There exists no ground truth for where the bubbles actually were, so I compare against the output of Aleph's fully beamformed pipeline. I assign three figures of merit:

- **Time** in ms per frame; how long does each frame take? (the processing rate)
- **Found** of the positions that Aleph tracked, how many did my pipeline track too? [^match] A low amount means it's missing bubbles
- **Extra** of the positions my pipeline tracked, how many did Aleph not have? These could be noise or bubbles they missed.

Say Aleph tracked 100 positions, mine tracked 80, and 60 of them match: mine found 60%, and 25% of its own are extra.

Found and extra only convey performance as a pair; being pickier about what counts as a bubble means less extra, but also less found. Aleph's tracks aren't perfect either, so it shouldn't be expected to reach 100% [^ceiling].

[^match]: Two positions count as the same if they're within about 0.75 mm (2 mm between slices, where the grid is coarser) and 3 frames of each other 
[^ceiling]: With one setting changed (number of patterns the SVD filter removes), Aleph's own pipeline only found 84% of its original positions on four calm recordings, and 46% on four ones with a lot of motion.

## Initial GPU Implementation

The recording metadata for Aleph's data indicates that the scanner was operating at a frequency of 222 Hz, which meant that a new frame arrived every 4.5 ms. The beamforming + bubble tracking algorithm would need to then run in that window. Although blood flow responds to neuron activity over seconds [@hillman2014], falling behind on the scanner rate wouldn't be ideal. If the frame time takes even slightly longer than 4.5 ms, the frames pile up and the delay keeps growing.

### Baseline

Implementing @alg:das directly in `NumPy` provides a CPU baseline for the workflow. A frame is a 3D image made up of 25 flat slices, side by side, each showing width and depth. Each slice takes 2.7 seconds, mostly because an inherently parallel workflow is run sequentially on the CPU. At that speed, beamforming a single second of scanning would take over four hours. The easiest way onto the GPU is just a swap of `NumPy` with `CuPy`, which is a drop-in replacement, but the swap only got it down to 2.1 seconds per slice. The code looped over pulses and sensors one at a time and launched several small GPU operations for each. Vectorizing, or replacing the small launches with a few large operations that cover every pulse and sensor at once, brought it down to 59.4 ms [^cupy].

[^cupy]: Average 59.4 ms\
    p95 61.5 ms\
    p99 61.6 ms\
    Worst 61.7 ms

#### Kernels and Triton

Each of the operations that was launched is called a kernel: a function that the GPU runs many times at once for different pieces of the data. A challenge with `CuPy` is that the kernels are premade, meaning that their implementation may be suboptimal for low latency. For example, every step of the math runs separately and writes its full result to memory before the new one starts.

Triton is a programming language that lets you write your own kernels in Python. Each kernel takes a block of pixels, does every step of @alg:das for them, and only keeps a running sum. My first Triton kernel beamformed the same slice in 1.28 ms [^triton] (@fig:race). The rest of the pipeline was a mix of Triton, CuPy, and the CPU. With all 25 slices, a frame took 33.6 ms [^full]. That's about 2,000 times faster than the CPU, and still 7 times too slow.

[^triton]: Average 1.28 ms\
    p95 1.5 ms\
    p99 1.6 ms\
    Worst 1.8 ms

[^full]: Logged once, so no p95, p99 or range

![Beamforming one slice with CuPy and with Triton, about 170 times slower than real. The slice is from Aleph Neuro, whose data this is [@aleph2026].](race.svg){#fig:race}

### Removing Waste

Beamforming is the biggest box in @fig:stages, but even if it took no time, the other stages would still take about 18 ms. After looking at the flame chart, all three big stages were doing some extra work that didn't influence the result, so the first speed improvements can be targeted at these while detecting the same bubbles.

#### Fewer eigenvectors

The SVD filter gets its patterns by computing the eigenvectors of a 64 x 64 matrix, which compares each of the last 64 frames with every other one. That yields 64 eigenvectors (one per pattern), but the filter only removes the 13 strongest. Instead of computing all 64 eigenvectors, I now compute only the 13 that get removed, taking a frame from 33.6 to 26.3 ms.

#### Fixed-size fast Fourier transform (FFT) and skipping sensors

To find the cutoff from @sec:detecting-and-tracking-bubbles, the pipeline first smooths the sorted scores by averaging each one with its neighbors, so a small dip isn't mistaken for the real drop that determines the cutoff. How many neighbors it uses depends on the length of the list, which changes almost every frame. `CuPy` fixes that number into the kernel, so each change meant compiling a new one, which could stall the pipeline for up to 900 ms. A fixed-size FFT finds the exact same cutoff without recompiling [^fft].

Beamforming was also spending time on sensors that added nothing. For 36% of readings, the sensor's weight is zero or the echo arrives after the recording ends. The kernel now works out which sensors each block of pixels could need and skips the rest, cutting beamforming by about 18%. Together, these took a frame from 26.3 to 20.2 ms.

[^fft]: Average 22.7 ms\
    p95 27.2 ms\
    p99 29.1 ms\
    Range 16.7–35.3 ms

### Trading Accuracy for Speed

After removing any extra work being done from beamforming, the next way to speed up the process was to reduce the amount that it had to beamform. Unlike the last fixes, this meant that the result would change.

#### Reduced Precision

Every time the pipeline found a bubble, it beamformed a finer patch around it to pin down its position. Then I checked what that was buying me. Positions moved by less than 0.1 mm, the pipeline found the same bubbles, and their paths were just as jittery. It cost about 3 ms a frame, so I dropped it.

I also replaced the exact sine and cosine calculations needed for every pixel and sensor with Maclaurin approximations, which changed the image by a few parts per million. This brought a frame down to 14.4 ms [^trig].

[^trig]: Average 14.4 ms\
    p95 18.1 ms\
    p99 19.4 ms\
    Range 11.5–20.5 ms

#### Fewer Slices

The 25 slices that make up a frame are only 0.55 mm apart, so I investigated if I could beamform fewer of the slices and still get a comparable result, thereby reducing the total work of the beamformer. Beamforming time nearly halves, from 7.1 to 3.9 ms, and a frame now took 9.8 ms [^slices]. It impacted accuracy very little: found went from 64% to 62% and extra from 29% to 25%. Other methods that reduce beamforming work, using fewer sensors, pulses, or wider pixels all lost more bubbles.

After beamforming was reduced, detection still took 2.9 ms, making it the biggest piece after beamforming.

[^slices]: Average 9.8 ms\
    p95 13.7 ms\
    p99 15.0 ms\
    Range 7.5–20.2 ms

### Rewriting Detection

While detection already ran on the GPU, it was through `CuPy` which split it into about 130 small operations per frame. When timing the actual GPU work, it was only 0.6 ms while the other 2.3 ms went to launching the operations and waiting for the results.

I replaced most of them with three Triton kernels:

1. Smoothing the image and adding up the brightness of each slice
2. Updating the background that each spot is compared to
3. Scoring every pixel, keeping ones that stand out from their neighbors and writing them to a list

Setting the cutoff still uses `CuPy`, but in fewer steps. The pipeline now only launches around 50 operations (@fig:operations) and detection now took 1.4 ms down from 2.9 with exactly the same detections. Along with smaller fixes to the beamforming and the filter, a frame now took 7.2 ms [^first] (@fig:stages).

![Detection on the GPU for one frame, (a) before and (b) after the rewrite, on the same time scale. Blue is what the three Triton kernels took over, and pale is when the GPU sits idle. (a) still had all 25 slices, and the thinnest marks are widened to show.](operations.svg){#fig:operations}

Across a single frame, the GPU now ran 65 operations instead of 179, but was still idle about half the time.

![Where the time of one frame goes, (a) at first and (b) to (d) after each part of this section. Blue is what the next part goes after. The laptop was in performance mode from (b) on.](stages.html){#fig:stages}

[^first]: Average 7.2 ms\
    p95 8.7 ms\
    p99 9.5 ms\
    Range 5.8–32.0 ms

## Reaching Real Time at 222 Hz

### Cheaper filter math

Not everything belongs on the GPU [^eigen]. The filter's 64 x 64 matrix is too small to keep it busy, so I compute the eigenvectors on the CPU, which is about twice as fast. The math library was splitting that work across several threads, and a single thread turned out to be faster still. I also now compare frames using every 16th pixel when building the matrix, which barely changed found or extra. Together, they brought a frame down to 6.2 ms [^filtermath].

[^eigen]: One might be tempted to put all matrix work on the GPU, but computing all 64 eigenvectors took 3.5 ms on the GPU and 1.7 ms on the CPU.

[^filtermath]: Average 6.2 ms\
    p95 7.4 ms\
    p99 8.1 ms\
    Range 5.2–11.6 ms

### Overlapping frames

After seeing the GPU sitting idle while the CPU was working, it seemed like the beamforming needed to be pipelined to an extent. Now the GPU starts beamforming the next frame in those gaps (@fig:overlap), which brought a frame to 5.5 ms [^overlap]. The cost is delay: positions come out one frame later, about 11 ms after a frame arrives instead of 6. 

[^overlap]: Average 5.5 ms\
    p95 6.3 ms\
    p99 7.2 ms\
    Range 4.1–10.8 ms

![Four frames on the GPU, (a) one at a time and (b) overlapping. A pale bar runs from when a frame arrives until its positions are out. Point at a frame to follow it.](overlap.html){#fig:overlap}

### A new beamforming kernel

```flame
one frame 6.1 ms: Before the new kernel, with 13 slices.
  **beamforming** 3.0 ms: Turns the readings into an image.
  filtering 1.0 ms: Removes the tissue.
  detection 0.9 ms: Finds the bubbles.
  other 1.2 ms: Copies the frame to the GPU and refines the positions.
```
: Time per stage before the new kernel, one frame at a time. {#fig:half}

Beamforming was still the biggest piece (@fig:half), so I rewrote its kernel around two shortcuts:

#### Reading Less

Sensors record at fixed moments, but an echo usually arrives between two of them, so the old kernel read both and blended them, for every pixel, sensor, and pulse. Now the halfway points are filled in once per frame, and each pixel just reads the closest value.

#### Symmetry

The sensors are laid out evenly around the center, so a slice on one side is exactly as far from its sensors as the mirrored slice is from the matching sensors on the other side (@fig:symmetry). The kernel works out those distances once and uses them for both slices. A frame now took 4.4 ms [^newkernel].

![Mirrored slices share their distances. (a) Slices 3 and 11, and the lines from one pixel in each to the 8 rows of sensors. (b) The length of those lines for all 13 slices (across) and 8 rows (down), darker for longer. The grey half is the blue half turned around, so it never has to be worked out. The positions are real, for a pixel 14 mm deep.](symmetry.svg){#fig:symmetry}

[^newkernel]: Average 4.4 ms\
    p95 5.5 ms\
    p99 6.2 ms\
    Range 3.2–10.5 ms\
    Found 61.0% to 61.8%, extra 27.4% to 28.2%, on 30 recordings

### Making room for tracking

Tracking hadn't been part of the frame time until now, and it adds 0.3 to 0.4 ms. To fit it in, I put frames in page-locked memory, which the GPU can copy from directly, and updated the cutoff every 4th frame, since only 1/64 of its scores change each time. Even with tracking, a frame took 4.1 ms [^second]. For the first time, the full pipeline was faster than the scanner.

[^second]: Average 4.1 ms\
    p95 5.5 ms\
    p99 6.4 ms\
    Range 1.9–16.4 ms

## Improving Accuracy

With the frame time finally under the 4.5 ms target, I revisited the filter and detector settings picked early on. They had been chosen using only a few recordings, which means those values may have been overfit. To avoid that, the new settings were tuned on one set of recordings and tested on others unseen.

### Checking the filter

The filter has two main settings: using the previous 64 frames and removing the strongest 13 patterns. I tried 30 combinations of parameters on 20 unseen recordings, then tested the best ones on 10 more kept aside. The one that seemed the best, 96 frames and 15 patterns, lost most of its lead on those 10 (@fig:settings). There it found 52% against the original's 50%, a gap small enough to be noise [^lead], so the original settings stayed.

![Percent found with each combination, (a) on the 20 recordings and (b) on the 10 kept aside. Short tracks are dropped until 80% of the rest matches Aleph's, so these are lower than the found numbers elsewhere. Point at one to compare it. The original is outlined in black.](filter-settings.html){#fig:settings}

[^lead]: A lead of 1.9 points, but with a different 10 recordings it could be anywhere from 3 points behind to 6 ahead (95% interval)

### Recordings with high tissue motion

No filter setting helped when the tissue moved a lot. Found dropped to between 21% and 35% on those recordings, compared to about 63% on the rest. That matters for an interface, which can't ask someone to hold perfectly still. Part of the problem was the scoring: Aleph's own tracks are unreliable there too [^ceiling], so matching them no longer said much.

To approach this problem, I planted 64 synthetic bubbles with known paths in each recording. That pointed to two fixes. Moving tissue spreads over more patterns, so a fixed 13 leaves some of it behind. Instead, the filter now averages the strength of the 34 weakest patterns, which are mostly noise, and removes every pattern more than 3 times stronger than that. This removes 11 to 13 patterns on calm recordings and 15 to 20 with motion.

Shallow bubbles were also being missed. What's left after filtering is about half as strong at 15 mm deep as at 30 mm, but every spot was scored against one background for its whole slice, so shallow bubbles rarely stood out. Each depth now gets its own background. Overall, the pipeline found 28.5% of the planted bubbles with motion, up from 15.6% [^planted].

[^planted]: 14 recordings of each kind, never used before\
    Without motion: 26.5% to 33.2%\
    13–17 mm deep, with motion: 2% to 17%\
    13–17 mm deep, without: 4% to 24%\
    For comparing versions, not for how many real bubbles the pipeline finds

### Detector tuning

The planted bubbles were also useful for tuning the detector. Using a narrower range of depths for the background and lowering the cutoff by 5% found 2 to 3 points more, with about as many false tracks. These changes resulted in an increase in the frame time up to 4.5 ms [^accuracy], right at the budget.

[^accuracy]: Average 4.5 ms\
    p95 6.0 ms\
    p99 7.1 ms\
    Range 2.1–13.9 ms

## Staying Real Time with Headroom

Averaging 4.5 ms only just keeps up with the 222 Hz target: with any slow frames, the pipeline starts falling behind. I needed some headroom in my aim for real time, so I went back for more speed.

### A bigger head start

When reviewing the flame charts, I saw that the GPU still ran out of work while the CPU computed eigenvectors. The pipeline was already beamforming the next frame in four pieces, but the first was too small to cover that wait. Making it 40% of the frame instead of 25% brought a frame to 3.96 ms [^headstart] without changing a single detection.

[^headstart]: Average 3.96 ms\
    p95 5.1 ms\
    p99 6.0 ms\
    Range 2.3–9.1 ms

### Dropping 64-bit precision

The detector ran in 64-bit, which this GPU computes about 60 times slower than 32-bit. Switching it to 32-bit, and having the beamformer read both halves of each complex sample at once, took a frame to 3.61 ms [^float]. I lost almost nothing for it: detections matched in all but 5 of 9,600 frames.

[^float]: Average 3.61 ms\
    p95 4.7 ms\
    p99 5.6 ms\
    Range 1.9–9.8 ms

### Cheaper launches

Every kernel launch costs the CPU time, and so does preparing the arrays it uses. The pipeline now prepares them once instead of every frame, and splits the next frame into two pieces instead of four. Beamforming also works on blocks of pixels half the size, so each block can skip more sensors. A frame now took 3.30 ms [^launches], and every detection stayed the same.

[^launches]: Average 3.30 ms\
    p95 4.6 ms\
    p99 5.7 ms\
    Range 2.2–8.9 ms
    
### Separate tracking process

Tracking only needs the list of bubbles, so it has no reason to hold up the next frame. It now runs in its own process while the pipeline moves on. At 3.10 ms [^speed], a frame is 11 times faster than in my first full version (@fig:speedups). That leaves about 1.4 ms of every frame for whatever comes next, like a model that learns to read it.

![Time per frame after each change. Each line starts at the step before it. Blue fits the 4.5 ms budget with tracking included, and red is time spent on accuracy. The last group was measured with the laptop cooled down and on the high performance plan.](speedups.svg){#fig:speedups}

### Keeping Up

The timings above came from runs a few seconds long, but an interface has to run continuously. So I replayed recorded data at the scanner's full rate for 10 minutes. Positions came out 7.7 ms after each frame arrived [^delay], only 4 of 133,458 frames took longer than 20 ms, and the last minute ran as fast as the first. Across 30 recordings, this version finds about 63% of the positions Aleph tracked, and about 31% of its own are extra.

The pipeline received its frames the same way it would from a scanner: one at a time, as they arrived. The one assumption is that a real scanner can write them straight into page-locked memory, where mine were already waiting [^pinned].

[^pinned]: If it can't, each frame needs an extra copy. That cost 0.3 to 0.6 ms in earlier versions, which would still fit the 4.5 ms budget on average.

[^delay]: Average 7.7 ms\
    p95 8.7 ms\
    p99 9.5 ms\
    Range 6.7–30.5 ms

## Towards Novel Modalities

Ultrasound provides an exciting modality for a general-purpose interface for the brain, but before it can act as one, it needs to keep up with brain activity.

With this work, it can. While blood takes seconds to respond to neurons, the pipeline is able to find bubbles moving through it about 8 ms after each frame arrives.

Next steps would entail running the pipeline on live ultrasound data, streaming straight from the probe with a person on the other end. A desktop-grade GPU would leave more room in every frame: to bring back the skipped slices, use finer pixels, and run other algorithms alongside the pipeline.

That opens the door to decoding. Models can already reconstruct what someone is looking at from their brain activity [@scotti2023], but it takes an MRI machine. Ultrasound has been used to decode which way a monkey was about to move [@norman2021], with part of the skull opened. This pipeline could give a model a live view of blood moving through the brain, from a probe about the size of a smartphone. It could learn what that movement means and possibly lead towards a *telepathic future* [@aleph2026].

I'm excited to see where this goes next.
