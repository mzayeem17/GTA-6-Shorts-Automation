import argparse, json, sys, os
from .pipeline import run_short_pipeline
from .config import Config

DEMO_SCRIPT = """Here is how to unlock a secret vault with over ten thousand dollars cash and a custom weapon in GTA 6 before doing a single mission! First, open your map and head to the Pelican Valley Grasslands swamp. Take an airboat straight out to this abandoned Crab Shack on the water. Before you head inside, run around the back of the shack and flip this hidden breaker switch to turn the main power back on. Now go inside to the side bedroom. Under the blacklight lamp, you will see a secret password scribbled on the wall: CLEAVES. Finally, walk over to the digital terminal by the giant vault door, punch in the code, and claim your ten thousand dollars and the exclusive Crab Shack weapon!"""

def main():
    parser = argparse.ArgumentParser(
        prog="gta_shorts",
        description="GTA 6 Shorts & Reels Automation — High-retention vertical gameplay shorts generator."
    )
    parser.add_argument("--script", type=str, help="Path to text file containing narration script, or inline text string.")
    parser.add_argument("--cuts", type=str, help="Path to JSON file containing cut list: [{\"src\": \"...\", \"ss\": 0.0, \"dur\": 3.5}].")
    parser.add_argument("--out", type=str, default="gta6_master_short.mp4", help="Output filename inside outputs/YYYY-MM-DD/")
    parser.add_argument("--lang", type=str, default="en", choices=["en", "hi", "hinglish"], help="Narration language.")
    parser.add_argument("--voice", type=str, default=None, help="Specific edge-tts voice override.")
    parser.add_argument("--demo", action="store_true", help="Run a verification demo using pre-configured cuts and script.")

    args = parser.parse_args()

    if args.demo:
        print("🎮 Running GTA 6 Shorts Automation Demo...")
        # Check if sample footage exists in discard
        sample_src = os.path.join(Config.DISCARD_DIR, "visual_timeline.mp4")
        if not os.path.exists(sample_src):
            print(f"Demo requires footage. Please provide --cuts <cuts.json> and --script <script.txt>.")
            sys.exit(1)
        cuts = [{"src": sample_src, "ss": 0.0, "dur": 40.5}]
        run_short_pipeline(DEMO_SCRIPT, cuts, "demo_gta6_short.mp4", language=args.lang)
        return

    if not args.script or not args.cuts:
        parser.print_help()
        sys.exit(1)

    # Read script
    if os.path.exists(args.script):
        with open(args.script, "r", encoding="utf-8") as f:
            script_text = f.read().strip()
    else:
        script_text = args.script.strip()

    # Read cuts
    with open(args.cuts, "r", encoding="utf-8") as f:
        cuts_plan = json.load(f)

    run_short_pipeline(
        script_text=script_text,
        cuts_plan=cuts_plan,
        output_filename=args.out,
        voice=args.voice,
        language=args.lang
    )

if __name__ == "__main__":
    main()
