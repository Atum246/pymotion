"""CLI tool for PyMotion — render, preview, manage templates."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="pymotion",
        description="PyMotion — Advanced lightweight video creation framework",
        epilog="Examples:\n"
               "  pymotion render my_video.py -o output.mp4\n"
               "  pymotion preview my_video.py\n"
               "  pymotion check\n"
               "  pymotion template list\n"
               "  pymotion template install social-pack\n",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── render ──────────────────────────────────────────────
    render_parser = subparsers.add_parser("render", help="Render a video from a Python script")
    render_parser.add_argument("input", help="Python script or JSON template")
    render_parser.add_argument("-o", "--output", default="output.mp4", help="Output file path")
    render_parser.add_argument("-c", "--codec", default="h264", help="Video codec (h264, h265, vp9, av1)")
    render_parser.add_argument("-q", "--quality", default="high", help="Quality (draft, standard, high, ultra)")
    render_parser.add_argument("--fps", type=float, default=0, help="Override FPS")
    render_parser.add_argument("--width", type=int, default=0, help="Override width")
    render_parser.add_argument("--height", type=int, default=0, help="Override height")
    render_parser.add_argument("--parallel", type=int, default=1, help="Parallel renders")

    # ── preview ─────────────────────────────────────────────
    preview_parser = subparsers.add_parser("preview", help="Preview a video frame")
    preview_parser.add_argument("input", help="Python script")
    preview_parser.add_argument("-t", "--time", type=float, default=0, help="Time in seconds")
    preview_parser.add_argument("-o", "--output", default="preview.png", help="Output image")

    # ── check ───────────────────────────────────────────────
    subparsers.add_parser("check", help="Check system dependencies (FFmpeg, etc.)")

    # ── template ────────────────────────────────────────────
    template_parser = subparsers.add_parser("template", help="Manage templates")
    template_sub = template_parser.add_subparsers(dest="template_cmd")
    template_sub.add_parser("list", help="List available templates")
    install_parser = template_sub.add_parser("install", help="Install a template")
    install_parser.add_argument("name", help="Template name")
    create_parser = template_sub.add_parser("create", help="Create a new template")
    create_parser.add_argument("name", help="Template name")

    # ── info ────────────────────────────────────────────────
    info_parser = subparsers.add_parser("info", help="Show video info")
    info_parser.add_argument("input", help="Video file")

    # ── version ─────────────────────────────────────────────
    subparsers.add_parser("version", help="Show version")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if args.command == "render":
        cmd_render(args)
    elif args.command == "preview":
        cmd_preview(args)
    elif args.command == "check":
        cmd_check()
    elif args.command == "template":
        cmd_template(args)
    elif args.command == "info":
        cmd_info(args)
    elif args.command == "version":
        from pymotion import __version__
        print(f"PyMotion v{__version__}")


def cmd_render(args):
    """Render a video."""
    input_path = args.input
    if not os.path.isfile(input_path):
        print(f"❌ File not found: {input_path}")
        sys.exit(1)

    print(f"🎬 PyMotion Renderer")
    print(f"   Input:  {input_path}")
    print(f"   Output: {args.output}")
    print(f"   Codec:  {args.codec}")
    print(f"   Quality: {args.quality}")
    print()

    start_time = time.time()

    if input_path.endswith(".py"):
        # Execute Python script
        import importlib.util
        spec = importlib.util.spec_from_file_location("pymotion_video", input_path)
        module = importlib.util.module_from_spec(spec)

        # Inject common namespace
        import pymotion
        module.__dict__.update({k: getattr(pymotion, k) for k in dir(pymotion) if not k.startswith("_")})
        module.__dict__["Video"] = pymotion.Video
        module.__dict__["Scene"] = pymotion.Scene
        module.__dict__["Text"] = pymotion.Text
        module.__dict__["Image"] = pymotion.Image
        module.__dict__["Shape"] = pymotion.Shape
        module.__dict__["Rect"] = pymotion.Rect
        module.__dict__["Circle"] = pymotion.Circle
        module.__dict__["BarChart"] = pymotion.BarChart
        module.__dict__["LineChart"] = pymotion.LineChart
        module.__dict__["PieChart"] = pymotion.PieChart
        module.__dict__["Transition"] = pymotion.Transition
        module.__dict__["Easing"] = pymotion.Easing
        module.__dict__["AudioTrack"] = pymotion.AudioTrack
        module.__dict__["ParticleEmitter"] = pymotion.ParticleEmitter
        module.__dict__["Group"] = pymotion.Group
        module.__dict__["Layer"] = pymotion.Layer
        module.__dict__["Camera"] = pymotion.Camera
        module.__dict__["LowerThird"] = pymotion.LowerThird
        module.__dict__["Countdown"] = pymotion.Countdown
        module.__dict__["ProgressBar"] = pymotion.ProgressBar
        module.__dict__["ChatBubble"] = pymotion.ChatBubble
        module.__dict__["Counter"] = pymotion.Counter
        module.__dict__["Ticker"] = pymotion.Ticker

        spec.loader.exec_module(module)

        # Find the Video object
        video = None
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if isinstance(attr, pymotion.Video):
                video = attr
                break

        if video is None:
            print("❌ No Video object found in script. Create a Video() instance.")
            sys.exit(1)

        # Apply overrides
        if args.width > 0:
            video.width = args.width
        if args.height > 0:
            video.height = args.height
        if args.fps > 0:
            video.fps = args.fps

        print(f"📐 {video}")
        print(f"   Scenes: {video.scene_count}")
        print(f"   Duration: {video.total_duration:.1f}s ({video.total_frames} frames)")
        print()

        def progress(current, total):
            pct = current / total * 100
            bar = "█" * int(pct / 2) + "░" * (50 - int(pct / 2))
            elapsed = time.time() - start_time
            eta = (elapsed / current * (total - current)) if current > 0 else 0
            print(f"\r   [{bar}] {pct:.1f}% ({current}/{total}) ETA: {eta:.0f}s", end="", flush=True)

        output = video.render(args.output, codec=args.codec, quality=args.quality, progress_callback=progress)
        print()
        elapsed = time.time() - start_time
        print(f"✅ Rendered in {elapsed:.1f}s → {output}")

    elif input_path.endswith(".json"):
        with open(input_path) as f:
            data = json.load(f)
        print(f"📋 Template: {data.get('name', 'unnamed')}")
        print("   (JSON template rendering coming soon)")
    else:
        print(f"❌ Unsupported file type: {input_path}")
        sys.exit(1)


def cmd_preview(args):
    """Preview a frame."""
    input_path = args.input
    if not os.path.isfile(input_path):
        print(f"❌ File not found: {input_path}")
        sys.exit(1)

    import importlib.util
    import pymotion

    spec = importlib.util.spec_from_file_location("pymotion_video", input_path)
    module = importlib.util.module_from_spec(spec)
    module.__dict__.update({k: getattr(pymotion, k) for k in dir(pymotion) if not k.startswith("_")})
    spec.loader.exec_module(module)

    video = None
    for attr_name in dir(module):
        attr = getattr(module, attr_name)
        if isinstance(attr, pymotion.Video):
            video = attr
            break

    if video is None:
        print("❌ No Video object found")
        sys.exit(1)

    frame = video.preview(args.time)
    frame.save(args.output)
    print(f"🖼️ Preview saved → {args.output}")


def cmd_check():
    """Check system dependencies."""
    print("🔍 PyMotion System Check")
    print("=" * 40)

    from pymotion import Video
    info = Video.check_ffmpeg()

    if info["available"]:
        print(f"✅ FFmpeg: {info['version']}")
        print(f"   Path: {info['path']}")
        print(f"   H.264: {'✅' if info['has_h264'] else '❌'}")
        print(f"   H.265: {'✅' if info['has_h265'] else '❌'}")
        print(f"   VP9:   {'✅' if info['has_vp9'] else '❌'}")
        print(f"   AV1:   {'✅' if info['has_av1'] else '❌'}")
        print(f"   ProRes:{'✅' if info['has_prores'] else '❌'}")
    else:
        print(f"❌ FFmpeg: {info.get('error', 'Not found')}")
        print("   Install: sudo apt install ffmpeg | brew install ffmpeg")

    # Check Python packages
    print()
    packages = ["PIL", "numpy", "pycairo", "pydub", "edge_tts", "matplotlib"]
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"✅ {pkg}")
        except ImportError:
            print(f"⚪ {pkg} (optional)")

    print()
    from pymotion import __version__
    print(f"🐍 PyMotion v{__version__}")


def cmd_template(args):
    """Template management."""
    if not args.template_cmd or args.template_cmd == "list":
        print("📋 Available Templates:")
        print("   • blank          — Empty video")
        print("   • social-media   — Social media posts")
        print("   • presentation   — Slide deck style")
        print("   • lower-third    — News-style lower thirds")
        print("   • data-viz       — Data visualization")
        print("   • promo          — Promotional video")
        print("   • tutorial       — Tutorial/how-to")
    elif args.template_cmd == "install":
        print(f"📦 Installing template: {args.name}")
        print("   (Template marketplace coming soon)")
    elif args.template_cmd == "create":
        print(f"✨ Creating template: {args.name}")
        print("   (Template creation coming soon)")


def cmd_info(args):
    """Show video info."""
    import subprocess
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", args.input],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            print(f"📹 Video Info: {args.input}")
            for stream in data.get("streams", []):
                if stream.get("codec_type") == "video":
                    print(f"   Resolution: {stream.get('width')}x{stream.get('height')}")
                    print(f"   FPS: {stream.get('r_frame_rate')}")
                    print(f"   Codec: {stream.get('codec_name')}")
                    print(f"   Duration: {stream.get('duration', 'N/A')}s")
            fmt = data.get("format", {})
            print(f"   Size: {int(fmt.get('size', 0)) / 1024 / 1024:.1f} MB")
            print(f"   Bitrate: {int(fmt.get('bit_rate', 0)) / 1000:.0f} kbps")
        else:
            print(f"❌ Could not read: {args.input}")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
