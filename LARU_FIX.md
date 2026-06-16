# Issue: LARU Performs Exactly Like LRU

## Problem

LARU hit rates = LRU hit rates (77.29%, 84.28%, 87.36%)

This means the predictor isn't helping at all.

## Root Cause

The `SimplePredictor` needs to be **updated during the simulation** as keys are accessed, but it's created fresh each time without state.

## Quick Fix

The issue is that each cache ratio creates a NEW predictor that doesn't learn from the trace.

## Solution

Create a SHARED predictor that persists across cache ratios and gets updated during simulation.

## Testing

Run with this fix and you should see:
- LARU hit rates > LRU hit rates
- LARU closes some of the OPT-LRU gap
- Different hit rates for LARU vs LRU

Expected improvement: 2-5% better hit rate for LARU
