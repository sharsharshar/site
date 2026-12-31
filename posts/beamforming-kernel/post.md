---
title: "Towards novel modalities of brain interfacing"
date: 2026-12-08
type: writeup
author:
  - Vikshar Rajesh
description: Real-time Triton kernels for beamforming and bubble detection for transcranial ultrasound localization microscopy data
hero: tbd
hero-alt: alt tbd
draft: true
---

for the hero: some type of real time visualization of the beamforming/bubble tracking with read data? dont know what that would require

(one idea: hero: ~12 s looping video. 1. faint head outline and probe, pulses go in, a box lights up (drawn) -> 2. inside the box, one real frame: tissue fades, bubbles appear -> 3. bubbles leave trails that build up into the vessels, with a counter of frames and ms per frame against 4.5. data: our tracks from all 216 recordings in `echobubbles/sample_ultratrace.h5`, `pipeline.py` + `tracker.py`)

*This work is based off of Aleph Neuro's [work](https://alephneuro.com/blog/ultrasound-brain) on non-invasive imaging of the brain utilzing ultrasound. The results from this work would not be possible without the data shared by Alpeh.*

Ultrasound imaging poses an exciting modality for interfacing with the brain. As neurons fire, more blood is delivered to those neurons, making a system that can extract this movement a good method for obeserving brain activity. Ultrasound also allows for imaging a large part of the brain with great resolution, lending it to be a good general-purpose mind interface (alpeh citation?)

for above?
Attwell, D. & Iadecola, C. (2002). The neural basis of functional brain imaging signals. Trends in Neurosciences, 25(12), 621–625. -> citation for the blood flow; hemodynamic response for neuron firing/brain activity

This summer, Aleph Neuro shared the most detailed vascular image of a living human brain (def needs citation). Through an intact skull, you can observe the blood flow through vessels within the brain. This was achieved by injecting sulfur hexafloruide contrast agents into the bloodstream and subseuquently imaging the brain using the Butterfly ultrasound-on-a-chip (link/citation needed). While this is an amazing step forward, the image was only created by beamforming the raw ultrasound data after a full scan was completed. Thats apppriate for a picture, but isn't sustainable for an interface; If we want to use intravascular movement as an analoge for neuron activity, and algorithm needs blood movement as it happens, not after the scan is over.

To work towards this goal, we impement a real time pipeline for extracting blood (bubble) movement from raw ultrasound data on an RTX 5060 [^gpu] able to process frames at 323 frames per second (3.10ms) [^speed], ahead of Alpeh's recording frequency of 222 frames per second (4.50ms).

[^gpu]: The portable version of the card, in an HP Omen Transcend 14. The implementation is limited to 75 W and not overclocked. It has 3,328 CUDA cores and 8 GB of GDDR7 video memory, and measures 17.2 TFLOP/s in 32-bit, 0.29 in 64-bit, and 368 GB/s from it's 8Gb of GDDR7 Memory.

[^speed]: Average 3.10 ms\
    p95 4.2 ms\
    p99 4.9 ms\
    Range 1.1–14.1 ms

## From Ultrasound to Bubbles

### Ultrasound and Delay-And-Sum Beamforming

Ultrasound works by sending out an acoustic pulse that's then reflected back into the source by the interal structures of whatever you're ultrasounding. The output of the ultrasound machine (in this case the Butterfly chip) is a set of recordings that encode what each ultrasound sensor heard over time after it sent out the pulse. There are many ways to turn this into an image, but the method we use is referred to delay and sum beamforming.

(some sort of moving picture of ultrasound going through a skull; visual demonstration of delay and sum?)

Delay and sum works by "guessing"; you select a pixel and the work backwards to see when an echo from that spot would have reached each sensor. When you read each sensor's signal at that moment and add them up, you can tell if a structure exists there or not by seeing if the sum is a large value. In the case where there isn't anything there, the sensor readings should mostly cancel out yielding a low sum. Algorithimically, it looks like this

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

Doing this for every pixel gives us one image per frame. This also lends itself well to a GPU implementation: every pixel is independent and doesn't depend on a previous one so it can be computed fully in parallel.

#### Aside: Image production without beamforming

When looking at the way delay and sum works, I noticed that "guessing andchecking" every pixel felt wasteful. The ultrasound sensors record a mix of tissue, sensor noise, and the actual blood movement (bubbles), and we have that data frae by frame. I thought that subtracting one frame from the next would cancel out tissue (since tissue is stationary and has little movement between frames). Noise doesnt cancel, but noise is random from frame to frame, meaning that any coherent movement should be bubbles. When implementing, what was left after subtracting was too close to noise to pick out bubbles, meaning that extracting bubble movement without beamforming isn't possible in this method.

### From image to bubbles

Beamforming provides an image thats still mostly tissue, so it takes a few more steps to get to bubbles and bubble movement.

#### Filtering out tissue

As mentioned in the aside, tissues looks almost the same from frame to frame while bubbles move. We use signular value decomposition (SVD) to split the paste frames into patterns, ordered from strongest to weakest. The strongest are mostly tissue, so the first version removes the top 13 [^filter].

[either moving or still visual of svd?]

Alpeh's pipeline does this over a full recording at once, but in real time we cannot imitate this function. Instead, we only use the last 64 frames.

[^filter]: Tested on one slice of three recordings. Just subtracting frames found 2% of the positions Aleph tracked, while this found 69%. Removing 10 or 16 patterns instead of 13 found 49% and 66%.

#### Detecting and tracking bubbles

With tissue gone, bubbles show up as bright spots, but so does some of the noise. We identify bubbles by scoring each spot by how far it stands out from the background, keeping ones above a cutoff. Bubbles tend to score high, while noise scores low. Like the filter, this only uses past frames: the background is a running average and the cutoff is derived from taking all the scores from the last 64 frames and sorting them from highest to lowest. This gives a curve with a few high scores that drop into a long tail of noise, and the cutoff is where the curve bends into the tail [^cutoff]. We then link spots from frame to frame to get each bubble's path. A track needs at least 5 detections to count, which gets rid of most one-off noise.

(detection figure, still: one real slice before the filter -> filtered -> bubbles above the cutoff -> sorted scores with the cutoff line. maybe interactive: drag the cutoff and bubbles come and go. data: `echobubbles/reference_full_acq0.h5`, Aleph's beamformed images, through `algo.py` on the cpu. pick a frame and slice with more bubbles, the middle slice of frame 100 has 2)

[^cutoff]: Tested on one slice of three recordings, this found 69% of the positions Aleph tracked, compared to 70% with their full-recording detector. The final pipeline updates the cutoff every 4th frame to save time.

### Scoring Results

There exists no ground truth for where the bubbles actually were, so we compare against the output of Aleph's fully beamformed popeline. We assign three figures of merit:

- **Time** in ms per frame; how long does each frame take? (our processing rate)
- **Found** of the positions that Alpeh tracked, how many did we track too? [^match] A low amount means we're missing bubbles
- **Extra** of the positions we tracked, how many did Aleph not have? These could be noise or bubbles they missed.

If Aleph tracked 100 positions, we tracked 80, and 60 of them are the same, we found 60% and 25% of ours are extra.

Found and extra only convey performance as a pair; being pickier about what counts as a bubble means less extra, but also less found. Aleph's tracks arent perfect either, so it shouldn't be expected to reach 100% [^ceiling].

[^match]: Two positions count as the same if they're within about 0.75 mm (2 mm between slices, where the grid is coarser) and 3 frames of each other 
[^ceiling]: With one setting changed (number of patterns the SVD filter removes), Aleph's own pipeline only found 84% of its original positions on four calm recordings, and 46% on four ones with a lot of motion.

## Initial GPU Implementation

The recording metadata for Alpeh's data indicate that the scanner was operating at a frequency of 222Hz, which meant that a new frame arrived every 4.5ms. The beamforming + bubble tracking algorithm would need to then run in that window. Although blood flow responds to neuron activity over seconds (citation), falling behind on the scanner rate wouldn't be ideal. If the frame time takes even slightly longer than 4.5ms, the frames pile up and the delay keeps growing.

### Baseline

Implementing @alg:das directly in `NumPy` provides a CPU baseline for the workflow. A frame is a 3D image made up of 25 flat slices, side by side, each showing width and depth. Each slice takes 2.7 seconds, much because an inherently paralell workflow is run sequentially on the CPU. The easiest way onto the GPU is just a swap of `NumPy` with `CuPy`, which is a drop in replacement, but the swap only got us down to 2.1 seconds per slice. The code looped over pulses and sensors one at a time and launched several small GPU operations for each. Vectorizing, or replacing the small launches with a few large operations that cover every pulse and sensor at once, brought it down to 59.4 ms [^cupy].

[^cupy]: Average 59.4 ms\
    p95 61.5 ms\
    p99 61.6 ms\
    Worst 61.7 ms

#### Kernels and Triton

Each of the operations that was launched is called a kernel: a function that the PU runs as many times at once for different pieces of the data. A challenge with `CuPy` is that the kernels are premade, meaning that its implementation may be suboptimal for low-latency. For example, every step of the match runs seperately and writes its full result to memory before the new one starts.

Triton is a programming language that lets us write our own kernels in Python. Each kernels takes a block of pixels, does every step of @alg:das for them, and only keeps a running sum. Our first Triton kernel beamformed the same slice in 1.28ms [^triton]. The rest of the pipeline was a mix of Triton, CuPy, and the CPU. With all 25 slices, a frame took 33.6 ms [^full].

[^triton]: Average 1.28 ms\
    p95 1.5 ms\
    p99 1.6 ms\
    Worst 1.8 ms

[^full]: Logged once, so no p95, p99 or range

(or maybe like a side by side improvement interactive visual of the cupy vs triton?)

```flame
one frame: The first full version, with all 25 slices.
  beamforming 12.0 ms: Turns the readings into an image. About 36% of the readings add nothing.
  filtering 8.8 ms: Removes the tissue.
    **eigenvectors** 5.3 ms: Computes all 64 patterns, when only 13 are needed.
  detection 8.1 ms: Finds the bubbles. Most of this is setting the cutoff.
  upload 1.2 ms: Copies the frame to the GPU and prepares it.
```
: Time per stage. {#fig:stages}

### Removing Waste

Beamforming is the biggest box in @fig:stages, but even if it took no time, the other stages would still take about 18ms. After looking at the flame chart, all three big stages were doing some extra work that didn't influence the result, so the first speed improvements can be targetted at these while detecting the same bubbles.

#### Fewer eigenvectors

The SVD filter gets its patterns by computing the eigenvectors of a 64 x 64 matrix, which compares each of the last 64 frames with every other one. That yields 64 eigenvectors (one per pattern), but the filter only removes the 13 strongest. Instead of computing all 64 eigenvectors, we can only compute the eigenvectors for the 13 that we remove, taking a frame from 33.6 to 26.3 ms.

(interactive or still? or moving?)

#### Implementing fixed-size Fast Fourier Transform (FFT)

To reliably find the cutoff described in @sec:detecting-and-tracking-bubbles, we first smooth the sorted list of scores by averaging each one with its neighbors, so a small drop isn't mistaken for the drop that determines the cutoff. How many neighbors we use depends on the length of the list, which changes almost every frame. `CuPy` fixes the number of neighbors into the kernels so each change to that value meant compiling a new one, which we saw stalled the pipeline for up to 900ms. Doing the same averaging with a fixed-size FFT calculated the exact same cutoff without recompiing, and brought a frame down to 22.7ms [^fft].

[^fft]: Average 22.7 ms\
    p95 27.2 ms\
    p99 29.1 ms\
    Range 16.7–35.3 ms

#### Skipping sensors

In @alg:das, each sensor recieves a weight based on how far it is to the side of the pixel in interest. We saw that in 36% of these sensor readings, the sensor does not contribute anything to its pixel. This is either because the sensor's weight is zero or the echo arrives after the recording ends. Regardless, we were still spending compute on those sensors that did not contribute. The kernel now works out which sensors each block of pixels could need and skips the rest. That cut beamforming by about 18% and a frame now took 20.2 ms.

### Trading Accuracy for Speed

After removing any extra work being done from beamforming, the next way to speed of the process was to reduce the amount that it had to beamform. Unlike the last fixes, this meant that the result would change.

```flame
beamforming: All the beamforming for one frame.
  image 8.8 ms: Beamforms all 25 slices. Fewer slices would shrink this whole box.
    **sine, cosine, weights** 3.1 ms: Worked out for every pixel and sensor.
  **fine patch** 3.4 ms: Filters the raw readings again, then beamforms a small, finer patch around each bubble to refine its position.
```
: Beamforming time breakdown in the 20.2ms version. The top box is an estimate from switching parts of the kernel off. {#fig:beamforming}

#### Dropping the fine patch

After finding a bubble, we beamformed a small, finer patch around it to refine its position. That process only refined positions by less than 0.1mm, didnt change which bubbles we found, and didn't make bubble trajectories any less jittery. Dropping that process took a frame from 20.2 to 17.0ms

#### Optimal sine and cosine

@alg:das requires sine and cosine calculations for every pixel and sensor due to the complex values are involved. Replacing the exact calculations of the function with a Maclaurin series approximation changes the image by a few parts per million, and brought frametimes down to 14.4ms [^trig].

[^trig]: Average 14.4 ms\
    p95 18.1 ms\
    p99 19.4 ms\
    Range 11.5–20.5 ms

#### Fewer Slices

The 25 slices that make up a frame are only 0.55mm apart, so we investigated if we can beamform less of the slices and still get a comparable result, thereby reducing the total work of the beamformer. Beamforming time nearly halves, from 7.1 to 3.9ms, and a frame now took 9.8ms [^slices]. It impacted accuracy very little: found went from 64% to 62% and extra from 29% to 25%. Other methods that reduce beamforming work, using fewer sensors, pulses, or wider pixels all lost more bubbles.

After beamforming reduced, detection still took 2.9 ms, making it the biggest piece after beamforming.

[^slices]: Average 9.8 ms\
    p95 13.7 ms\
    p99 15.0 ms\
    Range 7.5–20.2 ms

### Rewriting Detection

While detection already ran on the GPU, it was through `CuPu` which spit it into about 130 small operations per frame. When timing the actual GPU work, it was only 0.6ms while the other 2.3 ms went to launching the operations and waiting for the results.

We replaced mofr of them with three Triton kernels:

1. Smoothing the image and adding up the brightness of each slice
2. Updating the background that each spot is compared to
3. Scoring every pixel, keeping ones that stand out from their neighbors and writing them to a list

Setting the cutoff still uses `CuPy`, but in fewer steps. We now only launch around 50 operations and detection now takes 1.4 ms down from 2.9 with exactly the same detections. Along with smaller fixes to the beamforming and the filter, a frame now took 7.2 ms [^first].

(gpu timelines 1 and 2, still, on the same time scale, no ms values. data: `echobubbles/traces/1_early_4c87572.json` and `2_first_round_ab42410.json`, no gpu needed. caption: 1 is the 22.7 ms version with all 25 slices, so not all of the difference is detection)

Across a single frame, the GPU now ran 65 operations instead of 179, but was still idle for about half the time though.

[^first]: Average 7.2 ms\
    p95 8.7 ms\
    p99 9.5 ms\
    Range 5.8–32.0 ms

A frame was still 1.6 times over our budget. We could have closed most of that gap by cutting more: using half the sensors and larger pixels got a frame down to 4.67 ms, but found dropped from 62% to 35%. Instead, we had to make the same work run faster (rewrite).

## Second GPU Implementation

### Cheaper filter math

Not everything belongs on the GPU [^eigen]. The filter's 64 x 64 matrix is too small to keep it busy, so we compute the eigenvectors on the CPU, which is about twice as fast. The math library was splitting that work across several threads, and a single thread turned out to be faster still. We also now compare frames using every 16th pixel when building the matrix, which barely changed found or extra. Together, they brought a frame down to 6.2 ms [^filtermath].

[^eigen]: One might be tempted to put all matrix work on the GPU, but the filter's 64 x 64 matrix is too small to keep it busy; computing all 64 eigenvectors took 3.5 ms on the GPU and 1.7 ms on the CPU.

[^filtermath]: Average 6.2 ms\
    p95 7.4 ms\
    p99 8.1 ms\
    Range 5.2–11.6 ms

### Overlapping frames

After seeing the GPU sitting idle while the CPU was working, it seemed like the beamforming needed to be pipelined to an extent. Now the GPU starts beamforming the next frame in those gaps, which brought a frame to 5.5 ms [^overlap]. The cost is delay: positions come out one frame later, about 11 ms after a frame arrives instead of 6. 

[^overlap]: Average 5.5 ms\
    p95 6.3 ms\
    p99 7.2 ms\
    Range 4.1–10.8 ms

(gpu timeslines 7 and 5 able to hover, same time scale: one frame at a time then overlapping)

### A new beamforming kernel

Beamforming was still the biggest piece, so we rewrote its kernel around two shortcuts:

#### Reading Less

Sensors record at fixed moments, but an echo usually arrives between two of them, so the old kernel read both and blended them, for every pixel, sensor, and pulse. Now we fill in the halfway points once per frame, and each pixel just reads the closest value.

#### Symmetry

The sensors are laid out evenly around the center, so a slice on one side is exactly as far from its sensors as the mirrored slice is from the matching sensors on the other side. We work out those distances once and use them for both slices. A frame now took 4.4 ms [^newkernel].

(moving figure or something demonstrating this symmetry)

[^newkernel]: Average 4.4 ms\
    p95 5.5 ms\
    p99 6.2 ms\
    Range 3.2–10.5 ms\
    Found 61.0% to 61.8%, extra 27.4% to 28.2%, on 30 recordings

### Making room for tracking

Tracking hadn't been part of the frame time until now, and it adds 0.3 to 0.4 ms. To fit it in, we put frames in page-locked memory, which the GPU can copy from directly, and updated the cutoff every 4th frame, since only 1/64 of its scores change each time. Even with tracking, a frame took 4.1 ms, our first time under budget [^second].

[^second]: Average 4.1 ms\
    p95 5.5 ms\
    p99 6.4 ms\
    Range 1.9–16.4 ms
