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

*This work is based off of Aleph Neuro's [work](https://alephneuro.com/blog/ultrasound-brain) on non-invasive imaging of the brain utilzing ultrasound. The results from this work would not be possible without data shared by Alpeh.*

Ultrasound imaging poses an exciting modality for interfacing with the brain. As neurons fire, more blood is delivered to those neurons, making a system that can extract this movement a good method for obeserving brain activity. Ultrasound also allows for imaging a large part of the brain with great resolution, lending it to be a good general-purpose mind interface (alpeh citation?)

This summer, Aleph Neuro shared the most detailed vascular image of a living human brain (def needs citation). Through an intact skull, you can observe the blood flow through vessels within the brain. This was achieved by injecting sulfur hexafloruide contrast agents into the bloodstream and subseuquently imaging the brain using the Butterfly ultrasound-on-a-chip (link/citation needed). While this is an amazing step forward, the image was only created by beamforming the raw ultrasound data after a full scan was completed. Thats apppriate for a picture, but isn't sustainable for an interface; If we want to use intravascular movement as an analoge for neuron activity, and algorithm needs blood movement as it happens, not after the scan is over.

To work towards this goal, we impement a real time pipeline for extracting blood (bubble) movement from raw ultrasound data on an RTX 5060 [^gpu] able to process frames at 234 frames per second (4.27ms), ahead of Alpeh's recording frequency of 222 frames per second (4.50ms).

[^gpu]: The portable imeplementation of the graphics card contained in the Omen Transcend 14. The 5060 contains 3,328 CUDA cores and 8GB of GDDR7 Video Memory (up to about 384 GB/s). This implementation is limited to consuming 75W and was not overclocked within HP's OMEN Control Center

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

As mentioned in the aside, tissues looks almost the same from frame to frame while bubbles move. We use signular value decomposition (SVD) to split the paste frames into patterns, ordered from strongest to weakest. The strongest are mostly tissue, so the first version removes the top 13. [^filter]

[either moving or still visual of svd?]

Alpeh's pipeline does this over a full recording at once, but in real time we cannot imitate this function. Instead, we only use the last 64 frames.

[^filter]: Tested on one slice of three recordings. Just subtracting frames found 1% of the positions Aleph tracked, while this found 65%. Removing 10 or 16 patterns instead of 13 found 54% and 57%.

#### Detecting and tracking bubbles

With tissue gone, bubbles show up as bright spots, but so does some of the noise. We identify bubbles by scoring each spot by how far it stands out from the background, keeping ones above a cutoff. Like the filter, this only uses past frames: the background is a running average and the cutoff is set where the last 64 frames' scores drop from a few strong spots to a long tail of noise. [^cutoff] We then link spots from frame to frame to get each
bubble's path. A track needs at least 5 detections to count, which gets rid of most one-off noise.

[^cutoff]: Tested on one slice of three recordings, this found 69% of the positions Aleph tracked, compared to 70% with their full-recording detector. The final pipeline updates the cutoff every 4th frame to save time.

### Scoring Results

There exists no ground truth for where the bubbles actually were, so we compare against the output of Aleph's fully beamformed popeline. We assign three figures of merit:

- **Time** in ms per frame; how long does each frame take? (our processing rate)
- **Found** of the positions that Alpeh tracked, how many did we track too? [^match] A low amount means we're missing bubbles
- **Extra** of the positions we tracked, how many did Aleph not have? These could be noise or bubbles they missed.

If Aleph tracked 100 positions, we tracked 80, and 60 of them are the same, we found 60% and 25% of ours are extra.

Found and extra only convey performance as a pair; being pickier about what counts as a bubble means less extra, but also less found. Aleph's tracks arent perfect either, so it shouldn't be expected to reach 100%. [^ceiling]

[^match]: Two positions count as the same if they're within about 0.75 mm (2 mm) between slices, where the grid is coarser) and 3 frames of each other 
[^ceiling]: With one setting changed (number of patterns the SVD filter removes), Aleph's own pipeline only found 84% of its original positions on four calm recordings, and 46% on four ones with a lot of motion.

### Initial GPU Implementation
