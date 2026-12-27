# EEG cognitive engagement index

Compute a band-power ratio from eight EEG channels and publish one value per input sample over Lab Streaming Layer (LSL). The offline example uses only Python 3.9+ and takes no recordings.

## Try it without a headset

```bash
python RT_Engagement.py --demo
```

The synthetic example holds theta at 1 and alpha at 3 while beta rises from 1 to 4 and falls back. The bar should move from **0.25** to **1.00** and back to **0.25**.

## Connect a live stream

```bash
python -m pip install pylsl
python lsl_stream_detect.py
python RT_Engagement.py --stream AURA_Power_Power
```

Use a system with liblsl available. Start one matching outlet before running the script. Each sample must contain **40 linear power values** grouped by channel. Within each group of five, positions 2, 3 and 4 (one-based) are theta, alpha and beta. Check this order in your source before use. Raw voltages and dB values require conversion upstream.

The script divides the sum of beta power by the sum of alpha and theta power across channels. It skips negative, nonfinite or zero-denominator inputs. The output is a single float on `CEngStream` (type `Engagement`) timestamped at publication. Press Ctrl+C to stop.

## Interpretation

This unitless ratio is unbounded. Compare it against a consistent baseline and inspect artifacts before interpreting a change. The demo illustrates arithmetic only. It cannot establish an individual's attention, workload or performance.

**En español** · Ejecuta `python RT_Engagement.py --demo` para ver el índice sin diadema. Para usar EEG real, confirma que recibes potencias por banda en el orden indicado. El ejemplo procesa cada muestra en memoria sin guardar sesiones.
