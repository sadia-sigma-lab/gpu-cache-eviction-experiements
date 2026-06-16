#!/bin/bash
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
export PYTHONNOUSERSITE=1
python test_improved_model.py
