---
title: "Towards novel modalities of brain interfacing: Real-time beamforming of brain ultrasound data"
date: 2026-12-08
type: writeup
author:
  - Vikshar Rajesh
description: Real-time Triton kernels for beamforming transcranial ultrasound localization microscopy data
hero: tbd
hero-alt: alt tbd
draft: true
---

*This work is based off of Aleph Neuro's [work](https://alephneuro.com/blog/ultrasound-brain) on non-invasive imaging of the brain utilzing ultrasound. The results from this work would not be possible without data shared by Alpeh.*

Ultrasound imaging poses an exciting modality for interfacing with the brain. As neurons fire, more blood is delivered to those neurons, making a system that can extract this movement a good method for obeserving brain activity. Ultrasound also allows for imaging a large part of the brain with great resolution, lending it to be a good general-purpose mind interface (alpeh citation?)

This summer, Aleph Neuro shared the most detailed vascular image of a living human brain (def needs citation). Through an intact skull, you can observe the blood flow through vessels within the brain. This was achieved by injecting sulfur hexafloruide contrast agents into the bloodstream and subseuquently imaging the brain using the Butterfly ultrasound-on-a-chip (link/citation needed). While this is an amazing step forward, the image was only created by beamforming the raw ultrasound data after a full scan was completed. If we want to use intravascular movement as an analoge for neuron activity in an algorithm, there needs to be the ability to beamform and observe this ultrasound data in real time [refine sentence]. 

This article details how I was able to beamform raw ultrasound data in real time on a laptop gpu (rtx 5060) at the sampling rate of Aleph neuro's data

## Ultrasound, Delay and Sum Beamforming
