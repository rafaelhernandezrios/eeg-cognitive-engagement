"""Stream the beta / (alpha + theta) ratio from eight channels of band power."""
import argparse
import math
import sys


def engagement(sample):
    """Each channel contributes five consecutive band powers in the input."""
    if len(sample) != 40:
        raise ValueError("Expected 8 channels x 5 band powers")
    powers = [float(sample[k + offset]) for k in range(0, 40, 5)
              for offset in (1, 2, 3)]
    if any(not math.isfinite(p) or p < 0 for p in powers):
        raise ValueError("Use finite, nonnegative linear powers")
    denominator = sum(powers[::3]) + sum(powers[1::3])
    if not denominator:
        raise ValueError("Alpha plus theta is zero")
    return sum(powers[2::3]) / denominator


def demo():
    for beta in (1, 2, 3, 4, 3, 2, 1):
        value = engagement([0, 1, 3, beta, 0] * 8)
        print(f"beta={beta}  index={value:.2f}  " + "#" * round(24 * value))


def live(name):
    import pylsl
    streams = pylsl.resolve_byprop("name", name, timeout=5)
    if len(streams) != 1 or streams[0].channel_count() != 40:
        sys.exit("Expected exactly one 40-value stream named " + name)
    inlet = pylsl.StreamInlet(streams[0])
    info = pylsl.StreamInfo("CEngStream", "Engagement", 1,
                            pylsl.IRREGULAR_RATE, "float32", "ceng12345")
    outlet = pylsl.StreamOutlet(info)
    print(f"{name} -> CEngStream (Ctrl+C to stop)")
    try:
        while True:
            sample, _ = inlet.pull_sample(timeout=1.0)
            if sample is None:
                continue
            try:
                value = engagement(sample)
            except ValueError as error:
                print(f"Skipped sample: {error}", file=sys.stderr)
                continue
            outlet.push_sample([value])
    except KeyboardInterrupt:
        pass
    finally:
        inlet.close_stream()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Run synthetic data offline")
    parser.add_argument("--stream", default="AURA_Power_Power")
    args = parser.parse_args()
    if args.demo:
        demo()
    else:
        live(args.stream)
